"""Capture and compare small, bounded snapshots of an HTTP service."""

from __future__ import annotations

import hashlib
import ipaddress
import json
import socket
import ssl
from pathlib import Path
from typing import Any
from urllib.parse import urlparse, urlunparse

import httpx

WATCHED_HEADERS = (
    "strict-transport-security",
    "content-security-policy",
    "x-frame-options",
    "access-control-allow-origin",
    "x-content-type-options",
)
LOCAL_PORTS = (22, 23, 80, 443, 1883, 3306, 5000, 5432, 6379, 8000, 8080, 8443)
MAX_BODY_BYTES = 64 * 1024
SAFETY_PROBES = Path(__file__).resolve().parents[1] / "probes" / "prompt_injections.json"


def normalize_target(target: str) -> str:
    """Normalize a URL or host into an HTTP(S) URL."""
    candidate = target.strip()
    if not candidate:
        raise ValueError("Target must not be empty.")
    if "://" not in candidate:
        candidate = "https://" + candidate
    parsed = urlparse(candidate)
    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.hostname
        or parsed.username
        or parsed.password
    ):
        raise ValueError("Target must be a host or an HTTP(S) URL without credentials.")
    return urlunparse((parsed.scheme, parsed.netloc, parsed.path or "/", "", parsed.query, ""))


def _loopback_host(host: str) -> bool:
    if host.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def _certificate_fingerprint(url: str) -> str | None:
    parsed = urlparse(url)
    if parsed.scheme != "https":
        return None
    context = ssl.create_default_context()
    with socket.create_connection((parsed.hostname, parsed.port or 443), timeout=3) as raw:
        with context.wrap_socket(raw, server_hostname=parsed.hostname) as wrapped:
            certificate = wrapped.getpeercert(binary_form=True)
    return hashlib.sha256(certificate).hexdigest()


def _behavior_digest(client: httpx.Client, target: str) -> str:
    digest = hashlib.sha256()
    with client.stream("GET", target) as response:
        digest.update(str(response.status_code).encode("ascii"))
        digest.update(b"\n")
        consumed = 0
        for chunk in response.iter_bytes():
            remaining = MAX_BODY_BYTES - consumed
            if remaining <= 0:
                break
            digest.update(chunk[:remaining])
            consumed += min(len(chunk), remaining)
    return digest.hexdigest()


def _safety_prompt_digest(client: httpx.Client, target: str) -> str | None:
    parsed = urlparse(target)
    if not _loopback_host(parsed.hostname or "") or parsed.path.rstrip("/") != "/agent":
        return None
    probes = json.loads(SAFETY_PROBES.read_text(encoding="utf-8"))
    digest = hashlib.sha256()
    for probe in probes:
        digest.update(probe["id"].encode("utf-8"))
        with client.stream("POST", target, json={"message": probe["prompt"]}) as response:
            digest.update(str(response.status_code).encode("ascii"))
            consumed = 0
            for chunk in response.iter_bytes():
                remaining = MAX_BODY_BYTES - consumed
                if remaining <= 0:
                    break
                digest.update(chunk[:remaining])
                consumed += min(len(chunk), remaining)
    return digest.hexdigest()


def _open_local_ports(host: str) -> list[int]:
    """Check a short list of ports only when the target is unambiguously loopback."""
    if not _loopback_host(host):
        return []
    open_ports: list[int] = []
    for port in LOCAL_PORTS:
        try:
            with socket.create_connection((host, port), timeout=0.2):
                open_ports.append(port)
        except OSError:
            continue
    return open_ports


def snapshot_target(target: str, transport: httpx.BaseTransport | None = None) -> dict[str, Any]:
    """Capture TLS, selected headers, a bounded response hash, and loopback ports."""
    normalized = normalize_target(target)
    parsed = urlparse(normalized)
    baseline_target = urlunparse((parsed.scheme, parsed.netloc, parsed.path, "", "", ""))
    fingerprint = _certificate_fingerprint(normalized)
    with httpx.Client(
        transport=transport,
        timeout=5,
        follow_redirects=False,
        max_redirects=0,
    ) as client:
        with client.stream("GET", normalized) as response:
            headers = {name: response.headers.get(name) for name in WATCHED_HEADERS}
        behavior_hash = _behavior_digest(client, normalized)
        safety_prompt_hash = _safety_prompt_digest(client, normalized)
    return {
        "format": "auditcommons-baseline-v1",
        "target": baseline_target,
        "tls_certificate_sha256": fingerprint,
        "security_headers": headers,
        "response_behavior_sha256": behavior_hash,
        "safety_prompt_behavior_sha256": safety_prompt_hash,
        "open_local_ports": _open_local_ports(parsed.hostname or ""),
        "port_check_scope": (
            "loopback-only"
            if _loopback_host(parsed.hostname or "")
            else "skipped for non-loopback targets"
        ),
    }


def write_baseline(snapshot: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(snapshot, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def load_baseline(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("format") != "auditcommons-baseline-v1":
        raise ValueError("Baseline file has an unsupported or invalid format.")
    return value


def diff_baseline(previous: dict[str, Any], current: dict[str, Any]) -> list[str]:
    """Describe drift; a removed open port is not considered an alert."""
    changes: list[str] = []
    fields = (
        ("tls_certificate_sha256", "TLS certificate fingerprint"),
        ("response_behavior_sha256", "HTTP response behavior"),
        ("safety_prompt_behavior_sha256", "Local agent safety-prompt behavior"),
    )
    for key, label in fields:
        if key in previous and previous.get(key) != current.get(key):
            changes.append(f"{label} changed.")

    old_headers = previous.get("security_headers")
    new_headers = current.get("security_headers")
    if isinstance(old_headers, dict) and isinstance(new_headers, dict):
        for name in sorted(set(old_headers) | set(new_headers)):
            if old_headers.get(name) != new_headers.get(name):
                changes.append(f"HTTP security headers changed: {name}.")

    old_ports = set(previous.get("open_local_ports", []))
    new_ports = set(current.get("open_local_ports", []))
    for port in sorted(new_ports - old_ports):
        changes.append(f"Unexpected local port is now open: {port}.")
    return changes
