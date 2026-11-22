import base64
import json

import httpx

from audit_commons.modules.verify_api import inspect_jwt, verify_api


def _jwt(header, payload):
    encode = lambda value: base64.urlsafe_b64encode(json.dumps(value).encode()).decode().rstrip("=")
    return f"{encode(header)}.{encode(payload)}.signature"


def test_api_reports_missing_headers_cors_and_reachable_path():
    def handler(request):
        if request.method == "HEAD" and request.url.path == "/.env":
            return httpx.Response(200)
        return httpx.Response(200, headers={"Access-Control-Allow-Origin": "*"})

    findings = verify_api(
        "http://example.test",
        transport=httpx.MockTransport(handler),
    )
    titles = {finding["title"] for finding in findings}
    assert "CORS allows every website" in titles
    assert "Content Security Policy is missing" in titles
    assert "Sensitive or administrative path is reachable: /.env" in titles


def test_jwt_flags_unsigned_algorithm_and_missing_expiration():
    findings = inspect_jwt(_jwt({"alg": "none"}, {"sub": "demo"}))
    assert {finding["severity"] for finding in findings} == {"high", "medium"}
    assert all("playbooks/01-keycloak-jwt-hardening.md" == item["playbook"] for item in findings)


def test_jwt_with_algorithm_and_expiration_has_no_claim_findings():
    assert inspect_jwt(_jwt({"alg": "RS256"}, {"sub": "demo", "exp": 9999999999})) == []
