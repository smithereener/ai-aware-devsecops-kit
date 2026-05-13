from __future__ import annotations

import json
import os
from pathlib import Path
from datetime import datetime, timezone

import typer
from rich.console import Console

app = typer.Typer(help="AI-aware DevSecOps Kit (local-first)")
console = Console()

DEFAULT_DIR = Path('.aadevsecops')
ORIGIN_DIR = Path('.ai')

HOOK_PRE_PUSH = json.loads('"#!/usr/bin/env bash\\nset -euo pipefail\\n\\n# Fail if pushing code changes without AI origin metadata.\\n# This is not perfect control (hooks can be bypassed), but it makes compliance easy.\\n\\nchanged=$(git diff --name-only --cached || true)\\nif echo \\"$changed\\" | grep -E \'\\\\.(py|js|ts|java|go|cs|rb|php|cpp|c|h|tf|yml|yaml)$\' >/dev/null 2>&1; then\\n  if [ ! -f .ai/origin.json ]; then\\n    echo \\"[aadevsecops] Missing .ai/origin.json. Run: aadevsecops stamp --tool <tool> --model <model>\\" >&2\\n    exit 1\\n  fi\\nfi\\n\\nexit 0\\n"')
INSTALL_SH = json.loads('"#!/usr/bin/env bash\\nset -euo pipefail\\n\\nif [ ! -d .git ]; then\\n  echo \\"Not a git repo\\" >&2\\n  exit 1\\nfi\\n\\nmkdir -p .git/hooks\\ncp .aadevsecops/hooks/pre-push .git/hooks/pre-push\\nchmod +x .git/hooks/pre-push\\n\\nif command -v pre-commit >/dev/null 2>&1; then\\n  pre-commit install\\n  echo \\"[aadevsecops] pre-commit installed\\"\\nelse\\n  echo \\"[aadevsecops] pre-commit not found; install it to enable local checks\\" >&2\\nfi\\n\\necho \\"[aadevsecops] done\\"\\n"')


def _write(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@app.command()
def init(force: bool = typer.Option(False, help="Overwrite existing config")):
    """Initialize repo: create config, sample hooks, and pre-commit config."""
    if DEFAULT_DIR.exists() and not force:
        console.print("[yellow].aadevsecops already exists. Use --force to overwrite.[/yellow]")
        raise typer.Exit(code=1)

    cfg = {
        "required": {
            "ai_origin": True,
            "branch_flow": ["feature/*", "develop", "qa", "main"],
        },
        "hooks": {"pre_push": True},
        "scanners": {"secrets": "gitleaks"}
    }
    _write(DEFAULT_DIR/'config.json', json.dumps(cfg, indent=2))
    _write(DEFAULT_DIR/'hooks'/'pre-push', HOOK_PRE_PUSH)
    _write(DEFAULT_DIR/'install.sh', INSTALL_SH)

    pcfg_path = Path('.pre-commit-config.yaml')
    if not pcfg_path.exists() or force:
        pcfg_path.write_text(
            """repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.24.2
    hooks:
      - id: gitleaks
        args: [\"protect\", \"--staged\", \"--verbose\"]
""",
            encoding='utf-8'
        )

    console.print("[green]Initialized .aadevsecops[/green]")
    console.print("Next: run [bold]bash .aadevsecops/install.sh[/bold]")


@app.command()
def stamp(tool: str = typer.Option(...), model: str = typer.Option(...), note: str = typer.Option('', help="Short note (no secrets)")):
    """Create/refresh minimal AI-origin metadata in .ai/origin.json."""
    ORIGIN_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_by": {"tool": tool, "model": model},
        "timestamp_utc": _now_iso(),
        "user": os.environ.get('USER') or os.environ.get('USERNAME') or 'unknown',
        "note": note[:200],
        "prompt_sha256": None
    }
    (ORIGIN_DIR/'origin.json').write_text(json.dumps(payload, indent=2), encoding='utf-8')
    console.print("[green]Wrote .ai/origin.json[/green]")


@app.command()
def doctor():
    """Check whether repo is ready for AI-aware DevSecOps."""
    problems = []
    if not Path('.git').exists():
        problems.append('Not a git repository')
    if not DEFAULT_DIR.exists():
        problems.append('Missing .aadevsecops (run: aadevsecops init)')
    if Path('.git').exists() and not Path('.git/hooks/pre-push').exists():
        problems.append('Missing pre-push hook (run: bash .aadevsecops/install.sh)')

    if problems:
        console.print('[red]Doctor found issues:[/red]')
        for p in problems:
            console.print(f' - {p}')
        raise typer.Exit(code=1)

    console.print('[green]Looks good.[/green]')
