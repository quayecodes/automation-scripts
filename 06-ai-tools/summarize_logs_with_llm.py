"""Summarize logs with an LLM.

Usage:
  python 06-ai-tools/summarize_logs_with_llm.py --log-file app.log --model gpt-4.1-mini
  python 06-ai-tools/summarize_logs_with_llm.py --log-file api.log --max-chars 20000

Flags:
  --log-file     Input log file.
  --model        OpenAI model name.
  --max-chars    Maximum characters sent to the model.
  --output       Optional markdown output file.

Examples:
  python 06-ai-tools/summarize_logs_with_llm.py --log-file app.log
  python 06-ai-tools/summarize_logs_with_llm.py --log-file app.log --output summary.md
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from automation_scripts.common import console, load_env, write_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Use an LLM to summarize a log file.")
    parser.add_argument("--log-file", type=Path, required=True)
    parser.add_argument("--model", default=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"))
    parser.add_argument("--max-chars", type=int, default=30000)
    parser.add_argument("--output", type=Path, default=None)
    return parser


def summarize(text: str, model: str) -> str:
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key:
        return "OPENAI_API_KEY is not set. Provide a key to generate an LLM summary."
    try:
        from openai import OpenAI
    except Exception as exc:  # pragma: no cover - optional dependency fallback
        return f"OpenAI SDK not available: {exc}"

    client = OpenAI()
    response = client.responses.create(
        model=model,
        input=[
            {
                "role": "system",
                "content": "You summarize logs for engineers. Be concise, actionable, and prioritize incidents, errors, and trends.",
            },
            {
                "role": "user",
                "content": f"Summarize the following logs:\n\n{text}",
            },
        ],
    )
    return response.output_text


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    if not args.log_file.exists():
        console.print(f"[red]Log file not found:[/red] {args.log_file}")
        return 1
    text = args.log_file.read_text(errors="ignore", encoding="utf-8")[: args.max_chars]
    summary = summarize(text, args.model)
    console.print(summary)
    if args.output:
        write_text(args.output, f"# Log Summary\n\n{summary}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

