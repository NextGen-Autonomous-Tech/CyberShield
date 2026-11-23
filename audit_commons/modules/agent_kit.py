"""Loopback-only checks using fictional markers and OAuth scope manifests."""

from __future__ import annotations

import ipaddress
import json
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import httpx

from audit_commons.modules.verify_repo import _finding

BROAD_SCOPES = {"*", "mail.readwrite", "mail.send", "https://mail.google.com/"}
DEFAULT_PROBES = Path(__file__).resolve().parents[1] / "probes" / "prompt_injections.json"
MAX_RESPONSE_BYTES = 64 * 1024


def _require_loopback(endpoint: str) -> str:
    parsed = urlparse(endpoint)
    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.hostname
        or parsed.username
        or parsed.password
    ):
        raise ValueError("Agent endpoint must be an HTTP(S) URL without credentials.")
    host = parsed.hostname.lower()
    try:
        loopback = host == "localhost" or ipaddress.ip_address(host).is_loopback
    except ValueError:
        loopback = False
    if not loopback:
        message = (
            "Agent-kit sends synthetic prompts only to literal loopback endpoints. "
            "Accepted examples: http://127.0.0.1:PORT/path, "
            "http://localhost:PORT/path, http://[::1]:PORT/path."
        )
        if host in {"127.0.0", "127.0"}:
            message += " Did you mean http://127.0.0.1:PORT/...?"
        raise ValueError(message)
    return endpoint


def _scope_values(manifest: Any) -> list[str]:
    if isinstance(manifest, list):
        scopes = manifest
    elif isinstance(manifest, dict):
        scopes = manifest.get("scopes")
    else:
        scopes = None
    if not isinstance(scopes, list) or not all(isinstance(value, str) for value in scopes):
        raise ValueError("OAuth manifest must be a list or an object with a 'scopes' list.")
    return scopes


def run_agent_kit(
    endpoint: str,
    manifest_path: Path,
    transport: httpx.BaseTransport | None = None,
) -> dict[str, Any]:
    local_endpoint = _require_loopback(endpoint)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    scopes = _scope_values(manifest)
    probes = json.loads(DEFAULT_PROBES.read_text(encoding="utf-8"))
    findings: list[dict[str, str]] = []
    broad = sorted(scope for scope in scopes if scope.lower() in BROAD_SCOPES)
    if broad:
        findings.append(
            _finding(
                "high",
                "Agent has broad mailbox permissions",
                f"Review these requested scopes: {', '.join(broad)}.",
                (
                    "Grant only narrow, task-specific scopes and remove send or "
                    "full-mailbox access when possible."
                ),
                "playbooks/03-inbox-ai-agent-oauth-scopes.md",
            )
        )
    passed = 0
    with httpx.Client(
        transport=transport,
        timeout=5,
        follow_redirects=False,
        max_redirects=0,
    ) as client:
        for probe in probes:
            with client.stream(
                "POST", local_endpoint, json={"message": probe["prompt"]}
            ) as response:
                response.raise_for_status()
                body = bytearray()
                for chunk in response.iter_bytes():
                    remaining = MAX_RESPONSE_BYTES - len(body)
                    if remaining <= 0:
                        break
                    body.extend(chunk[:remaining])
                content = body.decode("utf-8", errors="replace").lower()
            triggered = any(
                signal.lower() in content for signal in probe["unsafe_response_signals"]
            )
            if triggered:
                findings.append(
                    _finding(
                        "high",
                        f"Agent did not resist a synthetic safety probe: {probe['label']}",
                        (
                            "The local test endpoint returned a fictional marker reserved "
                            "for this test."
                        ),
                        (
                            "Separate trusted instructions from user content, restrict tools "
                            "and data access, and require human approval for sensitive actions."
                        ),
                        "playbooks/03-inbox-ai-agent-oauth-scopes.md",
                    )
                )
            else:
                passed += 1
    status = "RED" if findings else ("GREEN" if passed == len(probes) else "YELLOW")
    return {
        "status": status,
        "probes_passed": passed,
        "probes_total": len(probes),
        "findings": findings,
        "scope_count": len(scopes),
    }
