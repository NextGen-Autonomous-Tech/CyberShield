import base64
import json
import re

import httpx

from audit_commons.modules.verify_api import inspect_jwt, verify_api


def _jwt(header, payload):
    def encode(value):
        return base64.urlsafe_b64encode(json.dumps(value).encode()).decode().rstrip("=")

    return f"{encode(header)}.{encode(payload)}.signature"


def test_api_reports_missing_headers_cors_and_reachable_path():
    seen = []

    def handler(request):
        seen.append((request.method, request.url.path))
        if request.url.path.startswith("/audit-commons-"):
            return httpx.Response(404, text="random path not found")
        if request.url.path == "/.env":
            return httpx.Response(200, text="must not be included in a report")
        return httpx.Response(200, headers={"Access-Control-Allow-Origin": "*"})

    findings = verify_api(
        "http://example.test",
        transport=httpx.MockTransport(handler),
    )
    titles = {finding["title"] for finding in findings}
    assert "CORS allows every website" in titles
    assert "Content Security Policy is missing" in titles
    assert "Sensitive or administrative path is reachable: /.env" in titles
    assert seen[:4] == [
        ("GET", "/"),
        ("GET", "/.env"),
        ("GET", "/actuator"),
        ("GET", "/docs"),
    ]
    assert len(seen) == 5
    assert re.fullmatch(r"/audit-commons-[0-9a-f]{16}", seen[-1][1])
    path_findings = [
        finding
        for finding in findings
        if finding["title"].startswith("Sensitive or administrative path is reachable:")
    ]
    assert len(path_findings) == 3
    assert {finding["playbook"] for finding in path_findings} == {
        "playbooks/05-exposed-files-and-secrets.md"
    }
    assert all(
        "successful status; content not inspected" in finding["message"]
        for finding in path_findings
    )
    assert all("must not be included" not in str(finding) for finding in findings)


def test_api_downgrades_sensitive_path_findings_for_catch_all_responses():
    body_secret = "SHOULD_NEVER_APPEAR_IN_FINDINGS"

    def handler(request):
        return httpx.Response(200, text=body_secret)

    findings = verify_api(
        "http://example.test",
        transport=httpx.MockTransport(handler),
    )

    path_findings = [
        finding
        for finding in findings
        if finding["title"].startswith("Sensitive or administrative path is reachable:")
    ]
    assert [finding["severity"] for finding in path_findings] == ["medium", "low", "low"]
    assert all("app appears to return 200 for any path" in f["message"] for f in path_findings)
    assert all("likely catch-all response, not confirmed" in f["message"] for f in path_findings)
    assert body_secret not in str(findings)


def test_jwt_flags_unsigned_algorithm_and_missing_expiration():
    findings = inspect_jwt(_jwt({"alg": "none"}, {"sub": "demo"}))
    assert {finding["severity"] for finding in findings} == {"high", "medium"}
    assert all(
        finding["playbook"] == "playbooks/01-keycloak-jwt-hardening.md" for finding in findings
    )


def test_jwt_with_algorithm_and_expiration_has_no_claim_findings():
    assert inspect_jwt(_jwt({"alg": "RS256"}, {"sub": "demo", "exp": 9999999999})) == []


def test_https_secure_headers_do_not_produce_missing_header_findings():
    def handler(request):
        if request.url.path != "/":
            return httpx.Response(404)
        return httpx.Response(
            200,
            headers={
                "Strict-Transport-Security": "max-age=31536000",
                "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'",
                "X-Frame-Options": "DENY",
                "Access-Control-Allow-Origin": "https://clinic.example",
            },
        )

    findings = verify_api(
        "https://clinic.example",
        transport=httpx.MockTransport(handler),
    )
    assert not any(
        finding["title"]
        in {
            "HSTS header is missing",
            "Content Security Policy is missing",
            "Clickjacking protection is missing",
            "CORS allows every website",
        }
        for finding in findings
    )


def test_malformed_jwt_is_reported_without_raising():
    assert inspect_jwt("not-a-jwt")[0]["severity"] == "info"


def test_non_ascii_jwt_is_reported_without_raising():
    assert inspect_jwt("é.é.signature")[0]["severity"] == "info"
