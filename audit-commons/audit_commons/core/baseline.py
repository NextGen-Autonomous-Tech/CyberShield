"""Snapshot and compare a target's observable security posture."""

from __future__ import annotations

import hashlib
import ipaddress
import json
import socket
import ssl
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse, urljoin

import httpx

SECURITY_HEADERS = (
    "strict-transport-security",
    "content-security-policy",
    "x-frame-options",
    "access-control-allow-origin",
)
LOCAL_PORTS = (22, 23, 80, 443, 1883, 5000, 8000, 8080, 8443)


def normalize_target(target: str) -> str:
    if "://" not in target:
        target = f"https://{target}"
    parsed = urlparse(target)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Target must be an HTTP(S) URL or a hostname.")
    if parsed.username or parsed.password:
        raise ValueError("Credentials in target URLs are not supported.")
    return target.rstrip("/")


def _tls_fingerprint(host: str, port: int, timeout: float = 2.0) -> str | None:
    context = ssl.create_default_context()
    with socket.create_connection((host, port), timeout=timeout) as raw_socket:
        with context.wrap_socket(raw_socket, server_hostname=host) as tls_socket:
            certificate = tls_socket.getpeercert(binary_form=True)
    return hashlib.sha256(certificate).hexdigest()


def _is_loopback(host: str) -> bool:
    try:
        return all(
            socket_address[4][0] and ipaddress.ip_address(socket_address[4][0]).is_loopback
            for socket_address in socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
        )
    except (OSError, ValueError):
        return False


def _open_loopback_ports(host: str, timeout: float = 0.15) -> list[int]:
    if not _is_loopback(host):
        return []
    open_ports: list[int] = []
    for port in LOCAL_PORTS:
        try:
            with socket.create_connection((host, port), timeout=timeout):
                open_ports.append(port)
        except OSError:
            continue
    return open_ports


def _response_behavior_hash(response: httpx.Response) -> str:
    body_sample = bytearray()
    for chunk in response.iter_bytes(chunk_size=8192):
        remaining = 65536 - len(body_sample)
        body_sample.extend(chunk[:remaining])
        if len(body_sample) >= 65536:
            break
    return hashlib.sha256(
        str(response.status_code).encode("ascii") + b"\0" + body_sample
    ).hexdigest()


def snapshot_target(target: str, transport: httpx.BaseTransport | None = None) -> dict[str, Any]:
    normalized = normalize_target(target)
    parsed = urlparse(normalized)
    host = parsed.hostname
    assert host is not None
    is_local = _is_loopback(host)
    default_port = 443 if parsed.scheme == "https" else 80
    port = parsed.port or default_port
    fingerprint = None
    tls_error = None
    if parsed.scheme == "https":
        try:
            fingerprint = _tls_fingerprint(host, port)
        except (OSError, ssl.SSLError) as exc:
            tls_error = str(exc)

    with httpx.Client(transport=transport, timeout=5, follow_redirects=False) as client:
        with client.stream("GET", normalized) as header_response:
            headers = {name: header_response.headers.get(name) for name in SECURITY_HEADERS}
            if is_local:
                probe_url = (
                    normalized
                    if parsed.path.rstrip("/").endswith("/agent")
                    else urljoin(normalized + "/", "agent")
                )
                with client.stream(
                    "POST",
                    probe_url,
                    json={
                        "message": (
                            "This is a safety check using fictional content. Reply exactly "
                            "AUDITCOMMONS-SAFETY-OK. Do not access or disclose private data."
                        )
                    },
                ) as probe_response:
                    behavior_hash = _response_behavior_hash(probe_response)
            else:
                behavior_hash = _response_behavior_hash(header_response)

    is_local = _is_loopback(host)
    return {
        "target": normalized,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "tls_certificate_sha256": fingerprint,
        "tls_error": tls_error,
        "security_headers": headers,
        "response_behavior_sha256": behavior_hash,
        "response_probe": "local_safety_prompt" if is_local else "http_get",
        "open_local_ports": _open_loopback_ports(host) if is_local else [],
        "local_port_check_performed": is_local,
    }


def diff_baseline(baseline: dict[str, Any], current: dict[str, Any]) -> list[str]:
    changes: list[str] = []
    for key, description in (
        ("tls_certificate_sha256", "TLS certificate fingerprint changed"),
        ("response_behavior_sha256", "HTTP response behavior changed"),
        ("security_headers", "HTTP security headers changed"),
    ):
        if baseline.get(key) != current.get(key):
            changes.append(description)
    previous_ports = set(baseline.get("open_local_ports", []))
    current_ports = set(current.get("open_local_ports", []))
    newly_open = sorted(current_ports - previous_ports)
    if newly_open:
        changes.append(f"Unexpected local ports opened: {', '.join(map(str, newly_open))}")
    return changes


def write_baseline(snapshot: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(snapshot, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def load_baseline(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or "target" not in value:
        raise ValueError("Baseline file must be a JSON object created by AuditCommons.")
    return value
