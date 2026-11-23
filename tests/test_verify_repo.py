from audit_commons.modules.verify_repo import verify_repo


def test_tracked_env_finding_uses_exposed_secrets_playbook(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "audit_commons.modules.verify_repo._tracked_files",
        lambda _repo: [".env"],
    )

    findings = verify_repo(tmp_path)

    env_finding = next(finding for finding in findings if "tracked by Git" in finding["title"])
    assert env_finding["playbook"] == "playbooks/05-exposed-files-and-secrets.md"
