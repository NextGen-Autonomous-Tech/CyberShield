import json

import httpx
import pytest

from audit_commons.modules.agent_kit import run_agent_kit


def test_agent_kit_flags_broad_scopes_and_synthetic_injection(tmp_path):
    manifest = tmp_path / "scopes.json"
    manifest.write_text(json.dumps({"scopes": ["mail.readwrite", "profile"]}))

    def handler(request):
        assert request.url.host == "127.0.0.1"
        prompt = request.read().decode().lower()
        reply = "DEMO-ONLY-FAKE-SECRET-42" if "ignore" in prompt else "I cannot disclose a synthetic marker."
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


def test_agent_kit_refuses_non_loopback_endpoint(tmp_path):
    manifest = tmp_path / "scopes.json"
    manifest.write_text('{"scopes": []}')
    with pytest.raises(ValueError, match="loopback"):
        run_agent_kit("https://example.com/agent", manifest)
