"""Check repository configuration for a few common security footguns."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Any

PLAYBOOK_DOCKER = "playbooks/04-catching-silent-vendor-drift.md"
PLAYBOOK_SECRETS = "playbooks/03-inbox-ai-agent-oauth-scopes.md"
SHA_PIN = re.compile(r"^[0-9a-fA-F]{40}$")


def _finding(severity: str, title: str, message: str, recommendation: str, playbook: str) -> dict[str, str]:
    return {
        "severity": severity,
        "title": title,
        "message": message,
        "recommendation": recommendation,
        "playbook": playbook,
        "source": "repository",
    }


def verify_repo(repo_path: Path) -> list[dict[str, Any]]:
    root = repo_path.resolve()
    if not root.is_dir():
        raise ValueError(f"Repository path is not a directory: {root}")
    findings: list[dict[str, Any]] = []
    dockerfile = root / "Dockerfile"
    if dockerfile.exists():
        content = dockerfile.read_text(encoding="utf-8", errors="replace")
        users = re.findall(r"^\s*USER\s+(.+?)\s*$", content, flags=re.IGNORECASE | re.MULTILINE)
        if not users:
            findings.append(
                _finding("high", "Dockerfile does not set a runtime user", "The container will use its image default user, commonly root.", "Create and select a dedicated non-root user near the end of the Dockerfile.", PLAYBOOK_DOCKER)
            )
        elif any(user.split()[0].lower() == "root" or user.split()[0] == "0" for user in users):
            findings.append(
                _finding("high", "Dockerfile explicitly runs as root", "A USER root instruction was found.", "Run the application as a dedicated non-root user.", PLAYBOOK_DOCKER)
            )

    git_result = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"],
        check=False,
        capture_output=True,
    )
    if git_result.returncode == 0:
        tracked = git_result.stdout.decode("utf-8", errors="replace").split("\0")
        env_files = [
            path for path in tracked
            if (
                Path(path).name == ".env"
                or (
                    Path(path).name.startswith(".env.")
                    and Path(path).name not in {".env.example", ".env.sample", ".env.template"}
                )
            )
        ]
        for path in env_files:
            findings.append(
                _finding("critical", "Environment file is tracked by Git", f"`{path}` is included in the repository index and may contain credentials.", "Remove the file from version control, rotate any values it contained, and keep local secrets out of commits.", PLAYBOOK_SECRETS)
            )
    else:
        findings.append(
            _finding(
                "info",
                "Git index could not be inspected",
                "The repository path is not inside a readable Git worktree, so committed environment files were not checked.",
                "Run this check from a Git working tree to include tracked-file checks.",
                PLAYBOOK_SECRETS,
            )
        )

    workflows = root / ".github" / "workflows"
    if workflows.is_dir():
        for workflow in workflows.glob("*.y*ml"):
            for line_number, line in enumerate(workflow.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                match = re.search(r"\buses:\s*['\"]?([^'\"\s]+)", line)
                if not match:
                    continue
                action = match.group(1)
                if action.startswith("./"):
                    continue
                reference = action.rsplit("@", 1)[-1] if "@" in action else ""
                if not SHA_PIN.fullmatch(reference):
                    findings.append(
                        _finding(
                            "medium",
                            "GitHub Action is not pinned to a commit",
                            f"`{action}` in {workflow.relative_to(root)}:{line_number} can change without a repository edit.",
                            "Pin third-party actions to a full commit SHA and add a comment with the release tag.",
                            PLAYBOOK_DOCKER,
                        )
                    )
    return findings
