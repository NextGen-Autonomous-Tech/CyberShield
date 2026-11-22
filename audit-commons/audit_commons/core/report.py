"""Structured JSON and human-readable Markdown security reports."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def build_report(target_url: str, findings: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "tool": "AuditCommons",
        "version": "0.1.0",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "target": target_url,
        "findings": findings,
        "summary": {
            "critical": sum(item["severity"] == "critical" for item in findings),
            "high": sum(item["severity"] == "high" for item in findings),
            "medium": sum(item["severity"] == "medium" for item in findings),
            "low": sum(item["severity"] == "low" for item in findings),
            "info": sum(item["severity"] == "info" for item in findings),
        },
    }


def render_markdown(report: dict[str, Any]) -> str:
    summary = report["summary"]
    lines = [
        "# AuditCommons Security Report",
        "",
        f"- **Target:** {report['target']}",
        f"- **Created:** {report['created_at']}",
        "",
        "## Scorecard",
        "",
        f"Critical: {summary['critical']} | High: {summary['high']} | "
        f"Medium: {summary['medium']} | Low: {summary['low']} | Info: {summary['info']}",
        "",
        "## Findings",
        "",
    ]
    if not report["findings"]:
        lines.append("No findings were reported by the selected checks.")
    for item in report["findings"]:
        lines.extend(
            [
                f"### [{item['severity'].upper()}] {item['title']}",
                "",
                item["message"],
                "",
                f"**Recommended next step:** {item['recommendation']}",
                f"**Playbook:** `{item['playbook']}`",
                "",
            ]
        )
    lines.extend(["---", "", "This report is a point-in-time aid, not a guarantee of security.", ""])
    return "\n".join(lines)


def write_report(report: dict[str, Any], out_path: Path) -> tuple[Path, Path]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    markdown_path = out_path.with_suffix(".md")
    out_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")
    return out_path, markdown_path
