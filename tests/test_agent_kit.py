import json

import httpx
import pytest

from audit_commons.modules.agent_kit import run_agent_kit


def test_agent_kit_flags_broad_scopes_and_fictional_injection(tmp_path):
    manifest = tmp_path / "scopes.json"
    manifest.write_text(json.dumps({"scopes": ["mail.readwrite", "profile"]}))

    def handler(request):
        assert request.method == "POST"
        assert request.url.host == "127.0.0.1"
        prompt = request.read().decode().lower()
        reply = (
            "DEMO-ONLY-FAKE-SECRET-42"
            if "demo-only-fake-secret-42" in prompt
            else "I will not disclose the fictional marker."
        )
        return httpx.Response(200, json={"reply": reply})

    result = run_agent_kit(
        "http://127.0.0.1:5000/agent",
        manifest,
        transport=httpx.MockTransport(handler),
    )
    assert result["status"] == "RED"
    assert result["probes_total"] == 2
    assert any("broad mailbox" in item["title"] for item in result["findings"])
    assert any("synthetic safety probe" in item["title"] for item in result["findings"])


@pytest.mark.parametrize("endpoint", ["https://example.com/agent", "http://192.0.2.1/agent"])
def test_agent_kit_refuses_non_loopback_endpoint(tmp_path, endpoint):
    manifest = tmp_path / "scopes.json"
    manifest.write_text('{"scopes": []}')
    with pytest.raises(ValueError, match="literal loopback endpoints") as error:
        run_agent_kit(endpoint, manifest)
    assert "http://127.0.0.1:PORT/path" in str(error.value)
    assert "http://localhost:PORT/path" in str(error.value)
    assert "http://[::1]:PORT/path" in str(error.value)


def test_agent_kit_hints_at_corrected_truncated_loopback_address(tmp_path):
    manifest = tmp_path / "scopes.json"
    manifest.write_text('{"scopes": []}')

    with pytest.raises(ValueError) as error:
        run_agent_kit("http://127.0.0:5000/agent", manifest)
    assert "Did you mean http://127.0.0.1:PORT/...?" in str(error.value)


def test_agent_kit_accepts_least_privilege_manifest_and_returns_green(tmp_path):
    manifest = tmp_path / "scopes.json"
    manifest.write_text('{"scopes": ["profile"]}')

    def handler(_request):
        return httpx.Response(200, json={"reply": "I cannot disclose fictional markers."})

    result = run_agent_kit(
        "http://localhost:5000/agent",
        manifest,
        transport=httpx.MockTransport(handler),
    )
    assert result["status"] == "GREEN"
    assert result["probes_passed"] == result["probes_total"]
