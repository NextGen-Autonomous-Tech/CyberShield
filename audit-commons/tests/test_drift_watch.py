from audit_commons.core.baseline import diff_baseline


def test_drift_diff_detects_headers_behavior_certificate_and_new_port():
    baseline = {
        "tls_certificate_sha256": "old-cert",
        "response_behavior_sha256": "old-body",
        "security_headers": {"content-security-policy": None},
        "open_local_ports": [5000],
    }
    current = {
        "tls_certificate_sha256": "new-cert",
        "response_behavior_sha256": "new-body",
        "security_headers": {"content-security-policy": "default-src 'self'"},
        "open_local_ports": [5000, 8080],
    }
    changes = diff_baseline(baseline, current)
    assert len(changes) == 4
    assert any("TLS certificate" in change for change in changes)
    assert any("HTTP response behavior" in change for change in changes)
    assert any("security headers" in change for change in changes)
    assert any("8080" in change for change in changes)


def test_removed_open_port_is_not_reported_as_unexpected_opening():
    baseline = {"open_local_ports": [5000, 8080]}
    current = {"open_local_ports": [5000]}
    assert diff_baseline(baseline, current) == []
