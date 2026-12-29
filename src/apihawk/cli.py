"""Command-line interface for APIHawk."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from . import __version__
from .collection import load_collection
from .core import execute_request
from .reports import write_html, write_json

app = typer.Typer(help="Test HTTP APIs from your terminal.", no_args_is_help=True,
                  add_completion=False)
console = Console()


def _show(results) -> None:
    table = Table(title="APIHawk results", header_style="bold cyan")
    table.add_column("Result", width=8)
    table.add_column("Test")
    table.add_column("Status", justify="right")
    table.add_column("Time", justify="right")
    for result in results:
        table.add_row("[green]PASS[/green]" if result.passed else "[red]FAIL[/red]",
                      result.name, str(result.status_code or "—"), f"{result.elapsed_ms:.2f} ms")
        for assertion in result.assertions:
            if not assertion.passed:
                console.print(f"  [red]↳ {assertion.name}: {assertion.message} "
                              f"(expected {assertion.expected!r}, got {assertion.actual!r})[/red]")
        if result.error:
            console.print(f"  [red]↳ {result.error}[/red]")
    console.print(table)
    console.print(f"[bold]{sum(r.passed for r in results)}/{len(results)} tests passed[/bold]")


@app.command()
def request(
    method: str = typer.Argument(..., help="HTTP method: GET, POST, PUT, PATCH or DELETE."),
    url: str = typer.Argument(..., help="Absolute API URL."),
    header: list[str] = typer.Option([], "--header", "-H", help="Header in 'Name: value' format."),
    bearer: Optional[str] = typer.Option(None, "--bearer", envvar="APIHAWK_TOKEN", help="Bearer token (or set APIHAWK_TOKEN)."),
    json_body: Optional[str] = typer.Option(None, "--json", help="JSON request body."),
    timeout: float = typer.Option(10.0, min=0.1, max=120.0, help="Request timeout in seconds."),
    insecure: bool = typer.Option(False, "--insecure", help="Disable TLS certificate verification (not recommended)."),
) -> None:
    """Send one HTTP request and inspect its response."""
    if not url.startswith(("http://", "https://")):
        raise typer.BadParameter("URL must start with http:// or https://")
    headers = {}
    for item in header:
        if ":" not in item:
            raise typer.BadParameter(f"Invalid header {item!r}; use 'Name: value'")
        key, value = item.split(":", 1)
        headers[key.strip()] = value.strip()
    if bearer:
        headers["Authorization"] = f"Bearer {bearer}"
    try:
        body = json.loads(json_body) if json_body is not None else None
    except json.JSONDecodeError as exc:
        raise typer.BadParameter(f"--json is not valid JSON: {exc}") from exc
    result = execute_request({"name": f"{method.upper()} {url}", "method": method,
                              "url": url, "headers": headers, "json": body},
                             timeout=timeout, verify_tls=not insecure)
    _show([result])
    if result.response_preview:
        console.print("\n[bold]Response preview[/bold]")
        console.print(result.response_preview[:500])
    if not result.passed:
        raise typer.Exit(1)


@app.command()
def run(
    collection: Path = typer.Argument(..., exists=True, readable=True, help="JSON or YAML test collection."),
    timeout: float = typer.Option(10.0, min=0.1, max=120.0, help="Per-request timeout in seconds."),
    json_report: Optional[Path] = typer.Option(None, "--json-report", help="Write a JSON report."),
    html_report: Optional[Path] = typer.Option(None, "--html-report", help="Write an HTML report."),
    insecure: bool = typer.Option(False, "--insecure", help="Disable TLS verification (not recommended)."),
) -> None:
    """Run all tests in a JSON or YAML collection."""
    try:
        tests = load_collection(collection)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        console.print(f"[red]Could not load collection: {exc}[/red]")
        raise typer.Exit(2) from exc
    results = [execute_request(test, timeout=timeout, verify_tls=not insecure) for test in tests]
    _show(results)
    if json_report:
        write_json(results, json_report)
        console.print(f"JSON report: {json_report}")
    if html_report:
        write_html(results, html_report)
        console.print(f"HTML report: {html_report}")
    if any(not result.passed for result in results):
        raise typer.Exit(1)


@app.command()
def version() -> None:
    """Show the installed APIHawk version."""
    console.print(f"APIHawk {__version__}")


if __name__ == "__main__":
    app()
