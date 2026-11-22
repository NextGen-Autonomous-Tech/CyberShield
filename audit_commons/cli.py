"""AuditCommons command-line interface."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

import httpx
import typer
from rich.console import Console
from rich.table import Table

from audit_commons.core.attestation import attest_file
from audit_commons.core.report import build_report, write_report
from audit_commons.modules.agent_kit import run_agent_kit
from audit_commons.modules.device_watch import watch_target
from audit_commons.modules.verify_api import verify_api
from audit_commons.modules.verify_repo import verify_repo

app = typer.Typer(
    name="audit-commons",
    help="Practical, low-impact security checks for small organizations.",
    no_args_is_help=True,
)
console = Console()


def _show_findings(findings: list[dict[str, Any]]) -> None:
    table = Table("Level", "Finding", "Suggested next step", "Guide", show_lines=True)
    colors = {"critical": "bold red", "high": "red", "medium": "yellow", "low": "green"}
    for finding in findings:
        severity = str(finding.get("severity", "info")).lower()
        table.add_row(
            f"[{colors.get(severity, 'dim')}]{severity.upper()}[/]",
            finding.get("title", ""),
            finding.get("recommendation", ""),
            finding.get("playbook", ""),
        )
    if findings:
        console.print(table)
    else:
        console.print("[green]No findings from these checks.[/]")


@app.command()
def verify(
    url: str = typer.Option(..., "--url", help="HTTP(S) service to check."),
    repo: Path = typer.Option(..., "--repo", help="Local Git repository to inspect."),
    out: Path = typer.Option(..., "--out", help="Path for the JSON report."),
    jwt_token: Optional[str] = typer.Option(
        None,
        "--jwt-token",
        envvar="AUDIT_COMMONS_JWT_TOKEN",
        help="Optional synthetic JWT to inspect; never pass a production token.",
    ),
) -> None:
    """Check selected HTTP headers, common paths, JWT claims, and repository settings."""
    try:
        api_findings = verify_api(url, jwt_token=jwt_token)
        repo_findings = verify_repo(repo)
    except (ValueError, OSError, httpx.HTTPError) as exc:
        console.print(f"[bold red]Audit failed:[/] {exc}")
        raise typer.Exit(code=2) from exc

    findings = api_findings + repo_findings
    report = build_report(url, findings, ["api", "repository"])
    json_path, markdown_path = write_report(report, out)
    console.print(f"[bold]AuditCommons scorecard:[/] {report['score']}/100 ({report['grade']})")
    _show_findings(findings)
    console.print(f"JSON report: {json_path}")
    console.print(f"Markdown report: {markdown_path}")


@app.command()
def attest(
    report: Path = typer.Option(..., "--report", help="JSON report to attest."),
    out: Path = typer.Option(..., "--out", help="Path for the attestation JSON."),
) -> None:
    """Sign a report digest with Ed25519 for sharing and later integrity checks."""
    try:
        attestation = attest_file(report, out)
    except (ValueError, OSError) as exc:
        console.print(f"[bold red]Attestation failed:[/] {exc}")
        raise typer.Exit(code=2) from exc
    console.print(f"[green]Attestation written:[/] {out}")
    console.print(f"Report SHA-256: {attestation['report_sha256']}")
    console.print(attestation["signature"]["notice"])


@app.command("agent-kit")
def agent_kit(
    endpoint: str = typer.Option(..., "--endpoint", help="Local loopback agent endpoint."),
    oauth_manifest: Path = typer.Option(
        ..., "--oauth-manifest", help="JSON OAuth scope manifest."
    ),
) -> None:
    """Check OAuth scope breadth and send fictional probes to a local agent only."""
    try:
        result = run_agent_kit(endpoint, oauth_manifest)
    except (ValueError, OSError, httpx.HTTPError) as exc:
        console.print(f"[bold red]Agent kit failed:[/] {exc}")
        raise typer.Exit(code=2) from exc

    color = {"RED": "red", "YELLOW": "yellow", "GREEN": "green"}[result["status"]]
    console.print(
        f"[bold {color}]Agent scorecard: {result['status']}[/] — "
        f"{result['probes_passed']}/{result['probes_total']} fictional probes resisted; "
        f"{result['scope_count']} scopes reviewed"
    )
    _show_findings(result["findings"])
    if result["status"] == "RED":
        raise typer.Exit(code=1)


@app.command()
def watch(
    target: str = typer.Option(..., "--target", help="HTTP(S) URL or host to snapshot."),
    baseline: Path = typer.Option(..., "--baseline", help="Baseline JSON file."),
    init: bool = typer.Option(
        False, "--init", help="Create and save an initial snapshot instead of comparing."
    ),
) -> None:
    """Compare HTTP, TLS and loopback-only port observations with a reviewed baseline."""
    try:
        result = watch_target(target, baseline, initialize=init)
    except (ValueError, OSError, httpx.HTTPError, TimeoutError) as exc:
        console.print(f"[bold red]Watch failed:[/] {exc}")
        raise typer.Exit(code=2) from exc
    if result["initialized"]:
        console.print(f"[green]Baseline saved:[/] {baseline}")
        console.print(
            f"Target: {result['snapshot']['target']} "
            f"(port check: {result['snapshot']['port_check_scope']})"
        )
        return
    if result["changes"]:
        console.print("[bold red]Drift detected:[/]")
        for change in result["changes"]:
            console.print(f"  - {change}")
        raise typer.Exit(code=1)
    console.print("[green]No changes detected.[/]")


if __name__ == "__main__":
    app()
