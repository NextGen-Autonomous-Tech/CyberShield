"""Create and verify portable Ed25519 attestations for report files."""

from __future__ import annotations

import base64
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

FORMAT = "auditcommons-attestation-v1"
KEY_ENV = "AUDIT_COMMONS_ED25519_PRIVATE_KEY"


def _canonical_json(value: dict[str, Any]) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode(
        "utf-8"
    )


def _private_key() -> Ed25519PrivateKey:
    configured = os.environ.get(KEY_ENV)
    if configured is None:
        return Ed25519PrivateKey.generate()
    try:
        raw_key = base64.b64decode(configured, validate=True)
        if len(raw_key) != 32:
            raise ValueError("the decoded key must be 32 bytes")
        return Ed25519PrivateKey.from_private_bytes(raw_key)
    except (ValueError, base64.binascii.Error) as exc:
        raise ValueError(
            f"{KEY_ENV} must contain a base64-encoded 32-byte Ed25519 private key."
        ) from exc


def create_attestation(report_path: Path) -> dict[str, Any]:
    """Sign the report digest. Without a configured key, the signing key is ephemeral."""
    report_bytes = report_path.read_bytes()
    private_key = _private_key()
    public_key = private_key.public_key()
    public_bytes = public_key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    attestation: dict[str, Any] = {
        "format": FORMAT,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "report_sha256": hashlib.sha256(report_bytes).hexdigest(),
        "signature": {
            "algorithm": "Ed25519",
            "public_key": base64.b64encode(public_bytes).decode("ascii"),
            "key_id": hashlib.sha256(public_bytes).hexdigest()[:16],
            "notice": (
                "The embedded key proves integrity only. Trust the signer only after "
                "validating this public key through a separate trusted channel."
            ),
        },
    }
    attestation["signature"]["value"] = base64.b64encode(
        private_key.sign(_canonical_json(attestation))
    ).decode("ascii")
    return attestation


def attest_file(report_path: Path, output_path: Path) -> dict[str, Any]:
    """Create and write an attestation JSON file."""
    attestation = create_attestation(report_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(attestation, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return attestation


def verify_attestation(attestation_path: Path, report_path: Path) -> bool:
    """Verify both the report digest and signature using the embedded public key."""
    try:
        attestation = json.loads(attestation_path.read_text(encoding="utf-8"))
        signature = attestation["signature"]
        public_bytes = base64.b64decode(signature["public_key"], validate=True)
        signature_bytes = base64.b64decode(signature["value"], validate=True)
        key_id = hashlib.sha256(public_bytes).hexdigest()[:16]
        if attestation.get("format") != FORMAT or signature.get("algorithm") != "Ed25519":
            return False
        if signature.get("key_id") != key_id:
            return False
        if hashlib.sha256(report_path.read_bytes()).hexdigest() != attestation.get(
            "report_sha256"
        ):
            return False
        unsigned = dict(attestation)
        unsigned_signature = dict(signature)
        unsigned_signature.pop("value", None)
        unsigned["signature"] = unsigned_signature
        Ed25519PublicKey.from_public_bytes(public_bytes).verify(
            signature_bytes, _canonical_json(unsigned)
        )
        return True
    except (
        OSError,
        ValueError,
        UnicodeError,
        KeyError,
        TypeError,
        json.JSONDecodeError,
        base64.binascii.Error,
        InvalidSignature,
    ):
        return False
