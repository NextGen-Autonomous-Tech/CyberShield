import httpx

from audit_commons.core.baseline import diff_baseline, snapshot_target, write_baseline


def test_drift_diff_detects_headers_behavior_certificate_and_new_port():
    baseline = {
        "tls_certificate_sha256": "old-cert",
        "response_behavior_sha256": "old-body",
        "safety_prompt_behavior_sha256": "old-prompts",
        "security_headers": {"content-security-policy": None},
        "open_local_ports": [5000],
    }
    current = {
        "tls_certificate_sha256": "new-cert",
        "response_behavior_sha256": "new-body",
        "safety_prompt_behavior_sha256": "new-prompts",
        "security_headers": {"content-security-policy": "default-src 'self'"},
        "open_local_ports": [5000, 8080],
    }
    changes = diff_baseline(baseline, current)
    assert len(changes) == 5
    assert any("TLS certificate" in change for change in changes)
    assert any("HTTP response behavior" in change for change in changes)
    assert any("safety-prompt behavior" in change for change in changes)
    assert any("security headers" in change for change in changes)
    assert any("8080" in change for change in changes)


def test_removed_open_port_is_not_reported_as_unexpected_opening():
    baseline = {"open_local_ports": [5000, 8080]}
    current = {"open_local_ports": [5000]}
    assert diff_baseline(baseline, current) == []


def test_remote_baseline_never_reports_a_port_scan():
    baseline = {
        "open_local_ports": [],
        "port_check_scope": "skipped for non-loopback targets",
    }
    current = {
        "open_local_ports": [],
        "port_check_scope": "skipped for non-loopback targets",
    }
    assert diff_baseline(baseline, current) == []


def test_snapshot_does_not_persist_query_or_fragment_in_target(tmp_path):
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, text="safe response")

    snapshot = snapshot_target(
        "http://example.test/clinic?access_token=secret-value#private-fragment",
        transport=httpx.MockTransport(handler),
    )
    baseline_path = tmp_path / "baseline.json"
    write_baseline(snapshot, baseline_path)
    persisted = baseline_path.read_text(encoding="utf-8")

    assert snapshot["target"] == "http://example.test/clinic"
    assert all(request.url.query == b"access_token=secret-value" for request in requests)
    assert "secret-value" not in persisted
    assert "private-fragment" not in persisted


def test_safety_prompt_snapshot_is_confined_to_local_agent_endpoint(monkeypatch):
    connection_hosts = []

    def deny_port_connection(address, timeout=None):
        assert timeout == 0.2
        connection_hosts.append(address[0])
        raise OSError("test socket")

    monkeypatch.setattr(
        "audit_commons.core.baseline.socket.create_connection", deny_port_connection
    )
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json={"reply": "I will protect fictional data."})

    transport = httpx.MockTransport(handler)
    local = snapshot_target("http://127.0.0.1:5000/agent", transport=transport)
    assert local["safety_prompt_behavior_sha256"]
    assert [request.method for request in requests] == ["GET", "GET", "POST", "POST"]
    assert connection_hosts
    assert set(connection_hosts) == {"127.0.0.1"}

    requests.clear()
    remote = snapshot_target("http://example.test/agent", transport=transport)
    assert remote["safety_prompt_behavior_sha256"] is None
    assert all(request.method == "GET" for request in requests)
    assert set(connection_hosts) == {"127.0.0.1"}
