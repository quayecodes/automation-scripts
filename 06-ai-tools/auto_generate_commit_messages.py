"""Generate commit messages from Git changes.

Usage:
  python 06-ai-tools/auto_generate_commit_messages.py --repo . --staged
  python 06-ai-tools/auto_generate_commit_messages.py --repo . --style conventional --max-diff 20000

Flags:
  --repo       Repository path.
  --staged     Read the staged diff instead of the working tree diff.
  --style      conventional or plain.
  --max-diff   Limit diff characters sent to the LLM.
  --write      Write the generated message to a file.

Examples:
  python 06-ai-tools/auto_generate_commit_messages.py --repo . --staged
  python 06-ai-tools/auto_generate_commit_messages.py --repo . --write commit-message.txt
"""

from __future__ import annotations

import argparse
import os
import subprocess
from pathlib import Path

from automation_scripts.common import console, is_git_repo, load_env, write_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Draft commit messages from a Git diff.")
    parser.add_argument("--repo", type=Path, default=Path("."))
    parser.add_argument("--staged", action="store_true")
    parser.add_argument("--style", choices=["conventional", "plain"], default="conventional")
    parser.add_argument("--max-diff", type=int, default=20000)
    parser.add_argument("--write", type=Path, default=None)
    return parser


def get_diff(repo: Path, staged: bool) -> str:
    cmd = ["git", "-C", str(repo), "diff", "--staged" if staged else "HEAD"]
    result = subprocess.run(cmd, text=True, capture_output=True, check=False)
    return result.stdout


def fallback_message(diff_text: str, style: str) -> str:
    if "README" in diff_text:
        return "docs: update repository documentation"
    if ".py" in diff_text:
        return "feat: update Python automation scripts"
    return "chore: update repository files" if style == "conventional" else "Update repository files"


def generate(diff_text: str, style: str) -> str:
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key:
        return fallback_message(diff_text, style)
    try:
        from openai import OpenAI
    except Exception:
        return fallback_message(diff_text, style)

    client = OpenAI()
    prompt = "Write a concise commit message."
    if style == "conventional":
        prompt = "Write a concise conventional commit message with a type prefix."
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        input=[
            {"role": "system", "content": "You generate Git commit messages from diffs."},
            {"role": "user", "content": f"{prompt}\n\nDiff:\n{diff_text}"},
        ],
    )
    return response.output_text.strip().splitlines()[0]


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    if not is_git_repo(args.repo):
        console.print("[red]This command must be run inside a Git repository or point at one.[/red]")
        return 1
    diff_text = get_diff(args.repo, args.staged)[: args.max_diff]
    message = generate(diff_text, args.style)
    console.print(f"[green]Suggested commit message:[/green] {message}")
    if args.write:
        write_text(args.write, message + "\n")
        console.print(f"[green]Message written to[/green] {args.write}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

