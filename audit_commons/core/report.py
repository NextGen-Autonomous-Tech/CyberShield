"""Build and write human-readable audit reports."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

SEVERITY_POINTS = {"critical": 35, "high": 20, "medium": 10, "low": 4, "info": 0}
SEVERITY_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}


def build_report(
    target: str,
    findings: list[dict[str, Any]],
    scan_types: list[str] | None = None,
) -> dict[str, Any]:
    """Create the stable JSON report shape shared by all audit commands."""
    ordered_findings = sorted(
        findings,
        key=lambda finding: SEVERITY_RANK.get(
            str(finding.get("severity", "info")).lower(),
            SEVERITY_RANK["info"],
        ),
    )
    score = max(
        0,
        100
        - sum(
            SEVERITY_POINTS.get(str(finding.get("severity", "info")).lower(), 0)
            for finding in ordered_findings
        ),
    )
    grade = "GREEN" if score >= 85 else "YELLOW" if score >= 60 else "RED"
    return {
        "format": "auditcommons-report-v1",
        "created_at": datetime.now(UTC).isoformat(),
        "target": target,
        "scan_types": scan_types or [],
        "score": score,
        "grade": grade,
        "finding_count": len(ordered_findings),
        "findings": ordered_findings,
    }


def render_markdown(report: dict[str, Any]) -> str:
    """Render a concise, plain-English companion to a JSON report."""
    lines = [
        "# AuditCommons Security Report",
        "",
        f"- **Target:** {report['target']}",
        f"- **Created:** {report['created_at']}",
        f"- **Score:** {report['score']}/100 ({report['grade']})",
        (
            "- **Scoring:** 100 minus per-finding points (critical 35, high 20, medium 10, "
            "low 4, info 0), floored at 0; GREEN 85+, YELLOW 60-84, RED below 60. "
            "Heuristic, not a calibrated probability or compliance measure; compare scores "
            "only with the same version of the weights."
        ),
        f"- **Findings:** {report['finding_count']}",
        "",
    ]
    findings = report.get("findings", [])
    if not findings:
        lines.extend(["## Findings", "", "No findings were reported by these checks.", ""])
    else:
        lines.extend(["## Findings", ""])
        for finding in findings:
            lines.extend(
                [
                    f"### {str(finding.get('severity', 'info')).upper()}: "
                    f"{finding.get('title', 'Finding')}",
                    "",
                    str(finding.get("message", "")),
                    "",
                    f"**Suggested next step:** {finding.get('recommendation', '')}",
                ]
            )
            if finding.get("playbook"):
                lines.append(f"**Guide:** `{finding['playbook']}`")
            lines.append("")
    lines.extend(
        [
            "---",
            (
                "This automated snapshot is a starting point, not a penetration test "
                "or a certification."
            ),
            "",
        ]
    )
    return "\n".join(lines)


def write_report(report: dict[str, Any], output_path: Path) -> tuple[Path, Path]:
    """Write JSON and Markdown reports; return both paths."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    markdown_path = output_path.with_suffix(".md")
    output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")
    return output_path, markdown_path
