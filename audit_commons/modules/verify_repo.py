"""Inspect tracked repository configuration without reading secret file contents."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Any

from audit_commons.modules.verify_api import PLAYBOOK_HEADERS

PLAYBOOK_JWT = "playbooks/01-keycloak-jwt-hardening.md"
ACTION_PATTERN = re.compile(r"^\s*uses:\s*([^\s#]+)", re.MULTILINE)
SHA_PATTERN = re.compile(r"^[0-9a-fA-F]{40}$")
SAFE_ENV_SUFFIXES = {".example", ".sample", ".template"}


def _finding(
    severity: str, title: str, message: str, recommendation: str, playbook: str
) -> dict[str, str]:
    return {
        "severity": severity,
        "title": title,
        "message": message,
        "recommendation": recommendation,
        "playbook": playbook,
        "source": "repository",
    }


def _tracked_files(repo: Path) -> list[str]:
    result = subprocess.run(
        ["git", "-C", str(repo), "ls-files", "-z"],
        check=False,
        capture_output=True,
    )
    if result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise ValueError(f"Could not list tracked files in {repo}: {detail}")
    return [
        name.decode("utf-8", errors="surrogateescape")
        for name in result.stdout.split(b"\0")
        if name
    ]


def _dockerfiles(repo: Path) -> list[Path]:
    ignored = {".git", ".venv", "venv", "node_modules"}
    return sorted(
        path
        for path in repo.rglob("Dockerfile*")
        if path.is_file() and not any(part in ignored for part in path.parts)
    )


def verify_repo(repo_path: Path) -> list[dict[str, Any]]:
    repo = repo_path.expanduser().resolve()
    if not repo.is_dir():
        raise ValueError(f"Repository path is not a directory: {repo}")
    findings: list[dict[str, Any]] = []

    for tracked in _tracked_files(repo):
        name = Path(tracked).name
        if name.startswith(".env") and Path(name).suffix not in SAFE_ENV_SUFFIXES:
            findings.append(
                _finding(
                    "high",
                    "A .env file is tracked by Git",
                    f"Tracked path: {tracked}. AuditCommons does not read or include its contents.",
                    (
                        "Remove the file from version control, rotate any exposed credentials, "
                        "and use a secret manager."
                    ),
                    PLAYBOOK_JWT,
                )
            )

    dockerfiles = _dockerfiles(repo)
    if not dockerfiles:
        findings.append(
            _finding(
                "info",
                "No Dockerfile was found",
                "Container runtime-user settings could not be checked.",
                "If this project builds a container, add a Dockerfile and run this check again.",
                PLAYBOOK_HEADERS,
            )
        )
    for dockerfile in dockerfiles:
        text = dockerfile.read_text(encoding="utf-8", errors="replace")
        users = re.findall(r"^\s*USER\s+([^\s#]+)", text, flags=re.IGNORECASE | re.MULTILINE)
        relative = dockerfile.relative_to(repo)
        if not users:
            findings.append(
                _finding(
                    "medium",
                    "Dockerfile does not set a runtime user",
                    f"{relative} does not contain a USER instruction.",
                    "Create a dedicated unprivileged user and set USER after installation steps.",
                    PLAYBOOK_HEADERS,
                )
            )
        elif any(user.lower() in {"root", "0", "0:0", "root:root"} for user in users):
            findings.append(
                _finding(
                    "high",
                    "Dockerfile runs as root",
                    f"{relative} contains a USER instruction selecting root.",
                    "Use a dedicated unprivileged runtime account instead of root.",
                    PLAYBOOK_HEADERS,
                )
            )

    workflows = repo / ".github" / "workflows"
    if workflows.is_dir():
        for workflow in sorted(workflows.glob("*.y*ml")):
            text = workflow.read_text(encoding="utf-8", errors="replace")
            for action in ACTION_PATTERN.findall(text):
                if action.startswith(("./", "docker://")) or "@" not in action:
                    continue
                reference = action.rsplit("@", 1)[1]
                if not SHA_PATTERN.fullmatch(reference):
                    findings.append(
                        _finding(
                            "medium",
                            "GitHub Actions dependency is not pinned to a commit",
                            f"{workflow.relative_to(repo)} uses {action}.",
                            (
                                "Pin third-party actions to a full commit SHA and document "
                                "the version in a comment."
                            ),
                            PLAYBOOK_HEADERS,
                        )
                    )
    return findings
