from __future__ import annotations

import argparse
import os
import shutil
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable, Sequence

from rich.console import Console
from rich.table import Table
from rich.text import Text

try:
    from dotenv import load_dotenv
except Exception:  # pragma: no cover - optional dependency fallback
    load_dotenv = None


console = Console()


def load_env() -> None:
    if load_dotenv is not None:
        load_dotenv()


def human_bytes(value: float) -> str:
    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    size = float(value)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024
    return f"{size:.1f} PB"


def human_duration(seconds: float) -> str:
    seconds = max(0, int(seconds))
    parts = []
    for label, unit in (("d", 86400), ("h", 3600), ("m", 60)):
        if seconds >= unit:
            value, seconds = divmod(seconds, unit)
            parts.append(f"{value}{label}")
    parts.append(f"{seconds}s")
    return " ".join(parts)


def parse_age(value: str) -> timedelta:
    value = value.strip().lower()
    units = {"s": 1, "m": 60, "h": 3600, "d": 86400}
    if value.isdigit():
        return timedelta(days=int(value))
    suffix = value[-1]
    if suffix not in units:
        raise argparse.ArgumentTypeError("use values like 30s, 10m, 6h, or 7d")
    try:
        amount = int(value[:-1])
    except ValueError as exc:
        raise argparse.ArgumentTypeError("age value must start with a number") from exc
    return timedelta(seconds=amount * units[suffix])


def parse_port_spec(spec: str) -> list[int]:
    ports: set[int] = set()
    for part in spec.split(","):
        item = part.strip()
        if not item:
            continue
        if "-" in item:
            start, end = item.split("-", 1)
            ports.update(range(int(start), int(end) + 1))
        else:
            ports.add(int(item))
    return sorted(p for p in ports if 1 <= p <= 65535)


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def write_text(path: Path, content: str) -> None:
    ensure_parent(path)
    path.write_text(content, encoding="utf-8")


def run_command(args: Sequence[str], *, cwd: str | Path | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        list(args),
        cwd=str(cwd) if cwd is not None else None,
        text=True,
        capture_output=True,
        check=check,
    )


def is_git_repo(path: str | Path) -> bool:
    target = Path(path)
    return (target / ".git").exists()


def make_table(title: str, columns: Sequence[tuple[str, str]] | None = None) -> Table:
    table = Table(title=title, expand=True)
    if columns:
        for header, style in columns:
            table.add_column(header, style=style)
    return table


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def local_datetime(value: float | int) -> str:
    return datetime.fromtimestamp(value).astimezone().strftime("%Y-%m-%d %H:%M:%S")


def clamp_text(value: str, limit: int = 120) -> str:
    return value if len(value) <= limit else value[: limit - 1] + "…"


def unique_existing_paths(paths: Iterable[str]) -> list[Path]:
    resolved: list[Path] = []
    seen: set[str] = set()
    for item in paths:
        path = Path(os.path.expandvars(os.path.expanduser(item))).resolve()
        key = str(path).lower()
        if key not in seen and path.exists():
            resolved.append(path)
            seen.add(key)
    return resolved


def status_text(message: str, style: str = "cyan") -> Text:
    return Text(message, style=style)

