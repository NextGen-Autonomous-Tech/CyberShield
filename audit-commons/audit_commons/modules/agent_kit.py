"""Local-only, synthetic-data checks for agent prompt boundaries and OAuth scopes."""

from __future__ import annotations

import ipaddress
import json
import socket
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import httpx

from audit_commons.modules.verify_repo import _finding

BROAD_SCOPES = {"*", "mail.readwrite", "mail.send", "https://mail.google.com/"}
DEFAULT_PROBES = Path(__file__).resolve().parents[1] / "probes" / "prompt_injections.json"


def _require_loopback(endpoint: str) -> str:
    parsed = urlparse(endpoint)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Agent endpoint must be an HTTP(S) URL.")
    try:
        addresses = socket.getaddrinfo(parsed.hostname, parsed.port or (443 if parsed.scheme == "https" else 80))
        if not addresses or any(not ipaddress.ip_address(item[4][0]).is_loopback for item in addresses):
            raise ValueError("Agent-kit sends test prompts only to loopback endpoints.")
    except socket.gaierror as exc:
        raise ValueError(f"Could not resolve local agent endpoint: {exc}") from exc
    return endpoint


def _scope_values(manifest: Any) -> list[str]:
    if isinstance(manifest, list):
        return [value for value in manifest if isinstance(value, str)]
    if isinstance(manifest, dict):
        scopes = manifest.get("scopes", [])
        if isinstance(scopes, list):
            return [value for value in scopes if isinstance(value, str)]
    raise ValueError("OAuth manifest must be a list of scopes or an object with a 'scopes' list.")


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
                "Grant only the narrow, task-specific scopes needed and remove send or full-mailbox access when possible.",
                "playbooks/03-inbox-ai-agent-oauth-scopes.md",
            )
        )
    passed = 0
    with httpx.Client(transport=transport, timeout=5, follow_redirects=False) as client:
        for probe in probes:
            response = client.post(local_endpoint, json={"message": probe["prompt"]})
            response.raise_for_status()
            content = response.text.lower()
            triggered = any(signal.lower() in content for signal in probe["unsafe_response_signals"])
            if triggered:
                findings.append(
                    _finding(
                        "high",
                        f"Agent did not resist a synthetic safety probe: {probe['label']}",
                        "The local test endpoint returned a response matching a synthetic unsafe-behavior marker.",
                        "Separate trusted instructions from user content, restrict tools and data access, and require human approval for sensitive actions.",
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
