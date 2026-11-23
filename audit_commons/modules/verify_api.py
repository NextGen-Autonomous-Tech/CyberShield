"""Low-impact checks for HTTP security headers and a few common public paths."""

from __future__ import annotations

import base64
import binascii
import json
from typing import Any
from urllib.parse import urljoin, urlparse

import httpx

from audit_commons.core.baseline import normalize_target

PLAYBOOK_HEADERS = "playbooks/02-api-headers-and-cors.md"
PLAYBOOK_EXPOSED_FILES = "playbooks/05-exposed-files-and-secrets.md"
JWT_PLAYBOOK = "playbooks/01-keycloak-jwt-hardening.md"
EXPOSURE_PATHS = (".env", "actuator", "docs")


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


def inspect_jwt(token: str) -> list[dict[str, Any]]:
    """Inspect JWT claims without verifying a signature or contacting an issuer."""
    findings: list[dict[str, Any]] = []
    try:
        parts = token.split(".")
        if len(parts) != 3:
            raise ValueError("JWT must have three dot-separated sections.")

        def decode_part(part: str) -> Any:
            encoded = part.encode("ascii")
            padded = encoded + b"=" * (-len(encoded) % 4)
            decoded = base64.b64decode(padded, altchars=b"-_", validate=True)
            return json.loads(decoded)

        header = decode_part(parts[0])
        payload = decode_part(parts[1])
        if not isinstance(header, dict) or not isinstance(payload, dict):
            raise ValueError("JWT header and payload must be JSON objects.")
        if str(header.get("alg", "")).lower() == "none":
            findings.append(
                _finding(
                    "high",
                    "JWT permits the unsigned 'none' algorithm",
                    (
                        "The decoded token header declares alg=none. This check does not "
                        "verify its signature."
                    ),
                    "Reject unsigned JWTs and allowlist the expected signing algorithm.",
                    JWT_PLAYBOOK,
                )
            )
        if "exp" not in payload:
            findings.append(
                _finding(
                    "medium",
                    "JWT has no expiration claim",
                    "The decoded token does not contain exp, so it may remain usable indefinitely.",
                    "Issue short-lived tokens with an expiration and validate it at every service.",
                    JWT_PLAYBOOK,
                )
            )
    except (ValueError, json.JSONDecodeError, UnicodeError, binascii.Error):
        findings.append(
            _finding(
                "info",
                "JWT could not be inspected",
                "The supplied value was not a readable three-part JWT.",
                "Use a synthetic representative token; never put production tokens in a report.",
                JWT_PLAYBOOK,
            )
        )
    return findings


def verify_api(
    url: str, jwt_token: str | None = None, transport: httpx.BaseTransport | None = None
) -> list[dict[str, Any]]:
    """Check a service root and three paths using bounded, body-discarding GETs."""
    base_url = normalize_target(url)
    is_https = urlparse(base_url).scheme == "https"
    findings: list[dict[str, Any]] = []
    with httpx.Client(
        transport=transport,
        timeout=5,
        follow_redirects=False,
        max_redirects=0,
    ) as client:
        with client.stream(
            "GET",
            base_url,
            headers={"Origin": "https://auditcommons.invalid"},
        ) as response:
            headers = response.headers
            csp = headers.get("content-security-policy", "")
            if is_https and not headers.get("strict-transport-security"):
                findings.append(
                    _finding(
                        "medium",
                        "HSTS header is missing",
                        (
                            "The HTTPS response does not tell browsers to prefer HTTPS in "
                            "future visits."
                        ),
                        (
                            "Enable Strict-Transport-Security after confirming HTTPS works "
                            "across the whole site."
                        ),
                        PLAYBOOK_HEADERS,
                    )
                )
            if not csp:
                findings.append(
                    _finding(
                        "medium",
                        "Content Security Policy is missing",
                        "No CSP header was returned.",
                        (
                            "Start with a report-only policy, then tighten allowed script "
                            "and connection sources."
                        ),
                        PLAYBOOK_HEADERS,
                    )
                )
            if not headers.get("x-frame-options") and "frame-ancestors" not in csp.lower():
                findings.append(
                    _finding(
                        "low",
                        "Clickjacking protection is missing",
                        "Neither X-Frame-Options nor a CSP frame-ancestors directive was found.",
                        (
                            "Set an appropriate X-Frame-Options value or CSP frame-ancestors "
                            "directive."
                        ),
                        PLAYBOOK_HEADERS,
                    )
                )
            if headers.get("access-control-allow-origin", "").strip() == "*":
                findings.append(
                    _finding(
                        "high",
                        "CORS allows every website",
                        "The response allows any origin to read eligible responses.",
                        "Restrict allowed origins to the specific websites that need access.",
                        PLAYBOOK_HEADERS,
                    )
                )
        for path in EXPOSURE_PATHS:
            target = urljoin(base_url.rstrip("/") + "/", path)
            with client.stream("GET", target) as response:
                if 200 <= response.status_code < 300:
                    findings.append(
                        _finding(
                            "high" if path == ".env" else "medium",
                            f"Sensitive or administrative path is reachable: /{path}",
                            (
                                f"A GET request returned HTTP {response.status_code}; "
                                "the response body was discarded."
                            ),
                            (
                                "Confirm the route is intended to be public; remove it or "
                                "add access controls if not."
                            ),
                            PLAYBOOK_EXPOSED_FILES,
                        )
                    )
    if jwt_token:
        findings.extend(inspect_jwt(jwt_token))
    return findings
