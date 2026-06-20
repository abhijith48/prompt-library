"""Command-line interface for the prompt library.

Examples
--------
    python cli.py list
    python cli.py validate
    python cli.py run sentiment_classifier            # runs its examples (needs API key)
    python cli.py run blog_outline --json results/blog.json
"""

from __future__ import annotations

import argparse
import json
import sys

from rich.console import Console
from rich.table import Table

from prompt_library.loader import load_all
from prompt_library.runner import run_examples

console = Console()


def _find(name: str):
    for t in load_all():
        if t.name == name:
            return t
    raise SystemExit(f"No template named '{name}'. Try: python cli.py list")


def cmd_list() -> int:
    table = Table(title="Prompt Library")
    table.add_column("Name", style="bold")
    table.add_column("Category")
    table.add_column("Ver")
    table.add_column("Checks", justify="right")
    table.add_column("Examples", justify="right")
    for t in load_all():
        table.add_row(t.name, t.category, t.version, str(len(t.checks)), str(len(t.examples)))
    console.print(table)
    return 0


def cmd_validate() -> int:
    # load_all() validates every template as it loads; reaching here means success.
    templates = load_all()
    console.print(f"[green]✓[/green] All {len(templates)} templates are valid.")
    return 0


def cmd_run(name: str, json_path: str | None) -> int:
    template = _find(name)
    console.print(f"[bold]{template.name}[/bold] v{template.version} — running {len(template.examples)} example(s)\n")
    results = run_examples(template)

    payload = []
    for r in results:
        status = "[green]PASS[/green]" if r.passed else "[red]FAIL[/red]"
        console.print(f"{status} inputs={list(r.inputs.values())[0][:60]!r}")
        for c in r.checks:
            mark = "[green]✓[/green]" if c.passed else "[red]✗[/red]"
            console.print(f"    {mark} {c.type}: {c.detail}")
        console.print(f"    [dim]{r.output[:200]}[/dim]\n")
        payload.append({
            "template": r.template, "version": r.version, "inputs": r.inputs,
            "output": r.output, "passed": r.passed,
            "checks": [{"type": c.type, "passed": c.passed, "detail": c.detail} for c in r.checks],
        })

    passed = sum(r.passed for r in results)
    console.print(f"[bold]{passed}/{len(results)} examples passed all checks[/bold]")

    if json_path:
        with open(json_path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2)
        console.print(f"[dim]Wrote {json_path}[/dim]")
    return 0 if passed == len(results) else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Prompt Library CLI")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="List all templates")
    sub.add_parser("validate", help="Validate all templates (no API calls)")
    p_run = sub.add_parser("run", help="Run a template's examples (needs API key)")
    p_run.add_argument("name")
    p_run.add_argument("--json", dest="json_path", default=None, help="Save results to JSON")

    args = parser.parse_args()
    if args.command == "list":
        return cmd_list()
    if args.command == "validate":
        return cmd_validate()
    if args.command == "run":
        return cmd_run(args.name, args.json_path)
    return 1


if __name__ == "__main__":
    sys.exit(main())
