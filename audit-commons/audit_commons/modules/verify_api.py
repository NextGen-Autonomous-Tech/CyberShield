"""Low-impact checks for HTTP security headers and common exposure paths."""

from __future__ import annotations

import base64
import json
from typing import Any
from urllib.parse import urljoin, urlparse

import httpx

from audit_commons.core.baseline import normalize_target

PLAYBOOK_HEADERS = "playbooks/02-api-headers-and-cors.md"
EXPOSURE_PATHS = (".env", "actuator", "docs")


def inspect_jwt(token: str) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    try:
        parts = token.split(".")
        if len(parts) != 3:
            raise ValueError("JWT must have three dot-separated sections.")
        header_bytes = base64.urlsafe_b64decode(parts[0] + "=" * (-len(parts[0]) % 4))
        payload_bytes = base64.urlsafe_b64decode(parts[1] + "=" * (-len(parts[1]) % 4))
        header = json.loads(header_bytes)
        payload = json.loads(payload_bytes)
        if header.get("alg", "").lower() == "none":
            findings.append(
                _finding(
                    "high",
                    "JWT permits the unsigned 'none' algorithm",
                    "The token header declares alg=none. This check only decodes the token; it does not verify its signature.",
                    "Reject unsigned JWTs and allowlist the expected signing algorithm.",
                    "playbooks/01-keycloak-jwt-hardening.md",
                )
            )
        if "exp" not in payload:
            findings.append(
                _finding(
                    "medium",
                    "JWT has no expiration claim",
                    "The decoded token does not contain exp, so it may remain usable indefinitely.",
                    "Issue short-lived tokens with an expiration and validate it at every service.",
                    "playbooks/01-keycloak-jwt-hardening.md",
                )
            )
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError, TypeError):
        findings.append(
            _finding(
                "info",
                "JWT could not be inspected",
                "The supplied value was not a readable three-part JWT.",
                "Provide a representative JWT if token claim checks are needed. Do not share production tokens in reports.",
                "playbooks/01-keycloak-jwt-hardening.md",
            )
        )
    return findings


def _finding(
    severity: str, title: str, message: str, recommendation: str, playbook: str
) -> dict[str, str]:
    return {
        "severity": severity,
        "title": title,
        "message": message,
        "recommendation": recommendation,
        "playbook": playbook,
        "source": "api",
    }


def verify_api(
    url: str, jwt_token: str | None = None, transport: httpx.BaseTransport | None = None
) -> list[dict[str, Any]]:
    base_url = normalize_target(url)
    is_https = urlparse(base_url).scheme == "https"
    findings: list[dict[str, Any]] = []
    with httpx.Client(transport=transport, timeout=5, follow_redirects=False) as client:
        with client.stream(
            "GET",
            base_url,
            headers={"Origin": "https://auditcommons.invalid"},
        ) as response:
            headers = response.headers
            if is_https and not headers.get("strict-transport-security"):
                findings.append(
                    _finding(
                        "medium",
                        "HSTS header is missing",
                        "The HTTPS response does not tell browsers to prefer HTTPS in future visits.",
                        "Enable Strict-Transport-Security after confirming HTTPS works across the whole site.",
                        PLAYBOOK_HEADERS,
                    )
                )
            if not headers.get("content-security-policy"):
                findings.append(
                    _finding("medium", "Content Security Policy is missing", "No CSP header was returned.", "Start with a report-only policy, then tighten allowed script and connection sources.", PLAYBOOK_HEADERS)
                )
            if not headers.get("x-frame-options") and "frame-ancestors" not in headers.get("content-security-policy", "").lower():
                findings.append(
                    _finding("low", "Clickjacking protection is missing", "Neither X-Frame-Options nor a CSP frame-ancestors directive was found.", "Set an appropriate X-Frame-Options value or CSP frame-ancestors directive.", PLAYBOOK_HEADERS)
                )
            cors = headers.get("access-control-allow-origin")
            if cors == "*":
                findings.append(
                    _finding("high", "CORS allows every website", "The response allows any origin to read eligible responses.", "Restrict allowed origins to the specific websites that need access.", PLAYBOOK_HEADERS)
                )
        for path in EXPOSURE_PATHS:
            target = urljoin(base_url + "/", path)
            response = client.head(target)
            if 200 <= response.status_code < 400:
                findings.append(
                    _finding(
                        "high" if path == ".env" else "medium",
                        f"Sensitive or administrative path is reachable: /{path}",
                        f"A HEAD request returned HTTP {response.status_code}. No response body was requested.",
                        "Confirm the route is intended to be public; remove it or add access controls if not.",
                        PLAYBOOK_HEADERS,
                    )
                )
    if jwt_token:
        findings.extend(inspect_jwt(jwt_token))
    return findings
