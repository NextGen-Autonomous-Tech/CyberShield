import json

from audit_commons.core.attestation import attest_file, verify_attestation


def test_attestation_verifies_report_and_detects_tampering(tmp_path):
    report = tmp_path / "report.json"
    attestation_path = tmp_path / "attestation.json"
    report.write_text('{"score": 90}\n')
    attestation = attest_file(report, attestation_path)
    assert attestation["signature"]["algorithm"] == "Ed25519"
    assert verify_attestation(attestation_path, report)

    report.write_text('{"score": 100}\n')
    assert not verify_attestation(attestation_path, report)


def test_attestation_rejects_modified_signature(tmp_path):
    report = tmp_path / "report.json"
    attestation_path = tmp_path / "attestation.json"
    report.write_text('{"score": 90}\n')
    attest_file(report, attestation_path)
    data = json.loads(attestation_path.read_text())
    data["signature"]["value"] = "AAAA"
    attestation_path.write_text(json.dumps(data))
    assert not verify_attestation(attestation_path, report)
