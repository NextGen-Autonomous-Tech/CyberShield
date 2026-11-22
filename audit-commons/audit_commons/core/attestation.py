"""Create verifiable attestations for a report."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.exceptions import InvalidSignature


def _canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def create_attestation(report: dict[str, Any], hmac_key: bytes | None = None) -> dict[str, Any]:
    report_digest = hashlib.sha256(_canonical_json(report)).hexdigest()
    payload = {
        "format": "auditcommons-attestation-v1",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "report_sha256": report_digest,
    }
    signed_bytes = _canonical_json(payload)
    if hmac_key:
        signature = hmac.new(hmac_key, signed_bytes, hashlib.sha256).digest()
        return {
            **payload,
            "signature": {
                "algorithm": "HMAC-SHA256",
                "value": base64.b64encode(signature).decode("ascii"),
                "key_id": hashlib.sha256(hmac_key).hexdigest()[:16],
            },
        }

    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()
    raw_public_key = public_key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    signature = private_key.sign(signed_bytes)
    return {
        **payload,
        "signature": {
            "algorithm": "Ed25519",
            "value": base64.b64encode(signature).decode("ascii"),
            "public_key": base64.b64encode(raw_public_key).decode("ascii"),
            "key_id": hashlib.sha256(raw_public_key).hexdigest()[:16],
        },
    }


def verify_attestation(attestation: dict[str, Any], hmac_key: bytes | None = None) -> bool:
    signature = attestation.get("signature", {})
    payload = {key: value for key, value in attestation.items() if key != "signature"}
    signed_bytes = _canonical_json(payload)
    try:
        value = base64.b64decode(signature["value"], validate=True)
        if signature["algorithm"] == "Ed25519":
            public_bytes = base64.b64decode(signature["public_key"], validate=True)
            Ed25519PublicKey.from_public_bytes(public_bytes).verify(value, signed_bytes)
            return True
        if signature["algorithm"] == "HMAC-SHA256" and hmac_key:
            expected = hmac.new(hmac_key, signed_bytes, hashlib.sha256).digest()
            return hmac.compare_digest(value, expected)
    except (KeyError, ValueError, TypeError, InvalidSignature):
        return False
    return False


def attest_file(report_path: Path, out_path: Path) -> dict[str, Any]:
    report = json.loads(report_path.read_text(encoding="utf-8"))
    key_from_environment = os.environ.get("AUDIT_COMMONS_HMAC_KEY")
    attestation = create_attestation(
        report,
        hmac_key=key_from_environment.encode("utf-8") if key_from_environment else None,
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(attestation, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return attestation
