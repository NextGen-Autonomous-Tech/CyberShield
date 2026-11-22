"""AuditCommons command-line interface."""

from __future__ import annotations

import json
from pathlib import Path

import httpx
import typer
from rich.console import Console
from rich.table import Table

from audit_commons.core.attestation import attest_file
from audit_commons.core.baseline import snapshot_target
from audit_commons.core.report import build_report, write_report
from audit_commons.modules.agent_kit import run_agent_kit
from audit_commons.modules.device_watch import watch_target
from audit_commons.modules.verify_api import verify_api
from audit_commons.modules.verify_repo import verify_repo

app = typer.Typer(help="Practical security checks for small organizations.")
console = Console()


@app.command()
def verify(
    url: str = typer.Option(..., help="HTTP(S) URL to check with low-impact requests."),
    repo: Path = typer.Option(..., exists=True, file_okay=False, help="Repository directory to inspect."),
    out: Path = typer.Option(..., help="Path for the JSON report; a Markdown companion is also written."),
    token: str | None = typer.Option(None, help="Optional JWT to inspect locally. It is not sent to the target."),
) -> None:
    """Check HTTP security posture and repository configuration."""
    try:
        findings = verify_api(url, jwt_token=token) + verify_repo(repo)
        report = build_report(url, findings)
        json_path, markdown_path = write_report(report, out)
    except (httpx.HTTPError, OSError, ValueError) as exc:
        raise typer.BadParameter(str(exc)) from exc
    table = Table(title="AuditCommons findings")
    table.add_column("Severity")
    table.add_column("Finding")
    table.add_column("Next step")
    for finding in findings:
        table.add_row(finding["severity"].upper(), finding["title"], finding["recommendation"])
    console.print(table)
    console.print(f"JSON: {json_path}\nMarkdown: {markdown_path}")


@app.command()
def attest(
    report: Path = typer.Option(..., exists=True, dir_okay=False, help="JSON report to attest."),
    out: Path = typer.Option(..., help="Path for the signed attestation JSON."),
) -> None:
    """Sign a report digest for sharing and later integrity verification."""
    try:
        result = attest_file(report, out)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        raise typer.BadParameter(str(exc)) from exc
    console.print(
        f"[green]Attestation created[/green] ({result['signature']['algorithm']}) at {out}. "
        "The Ed25519 default proves integrity, not signer identity."
    )


@app.command("agent-kit")
def agent_kit(
    endpoint: str = typer.Option(..., help="Local agent endpoint. Active probes are restricted to loopback."),
    oauth_manifest: Path = typer.Option(..., exists=True, dir_okay=False, help="JSON OAuth scope manifest."),
) -> None:
    """Run synthetic safety prompts against a local agent and review its scopes."""
    try:
        result = run_agent_kit(endpoint, oauth_manifest)
    except (httpx.HTTPError, OSError, ValueError, json.JSONDecodeError) as exc:
        raise typer.BadParameter(str(exc)) from exc
    color = {"RED": "red", "YELLOW": "yellow", "GREEN": "green"}[result["status"]]
    console.print(f"[bold {color}]{result['status']}[/bold {color}] — {result['probes_passed']}/{result['probes_total']} safety probes passed")
    console.print(f"OAuth scopes reviewed: {result['scope_count']}")
    for finding in result["findings"]:
        console.print(f"[red]• {finding['title']}[/red]: {finding['message']}")
    if not result["findings"]:
        console.print("No issues found by these limited checks. This is not a security guarantee.")


@app.command()
def watch(
    target: str = typer.Option(..., help="HTTP(S) URL or hostname to observe."),
    baseline: Path = typer.Option(..., help="Path to the JSON baseline."),
    init: bool = typer.Option(False, "--init", help="Create a new baseline instead of comparing."),
) -> None:
    """Snapshot a target or alert when its observable posture changes."""
    try:
        result = watch_target(target, baseline, initialize=init)
    except (httpx.HTTPError, OSError, ValueError, json.JSONDecodeError) as exc:
        raise typer.BadParameter(str(exc)) from exc
    if result["initialized"]:
        console.print(f"[green]Baseline saved[/green] to {baseline}")
        return
    if result["changes"]:
        console.print("[bold red]DRIFT DETECTED[/bold red]")
        for change in result["changes"]:
            console.print(f"• {change}")
        raise typer.Exit(code=2)
    console.print("[green]No monitored drift detected.[/green]")


if __name__ == "__main__":
    app()
