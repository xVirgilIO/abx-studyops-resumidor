"""I/O helpers for reading, cleaning, and writing transcripts."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import re
import shutil
from typing import Iterable


SUPPORTED_EXTS = {".txt", ".vtt"}


class InputError(ValueError):
    """Raised when an input file is invalid or unsupported."""


@dataclass(frozen=True)
class IngestResult:
    """Result of ingesting a file into the inbox."""

    source: Path
    copied_to: Path


def ensure_dir(path: Path) -> None:
    """Ensure a directory exists."""

    path.mkdir(parents=True, exist_ok=True)


def normalize_text(text: str) -> str:
    """Normalize text by removing tags and collapsing whitespace."""

    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def clean_vtt(vtt: str) -> str:
    """Remove timestamps and metadata from WebVTT content."""

    lines: list[str] = []
    for line in vtt.splitlines():
        s = line.strip()
        if not s or s.startswith("WEBVTT"):
            continue
        if "-->" in s:
            continue
        if s.isdigit():
            continue
        lines.append(s)
    return "\n".join(lines)


def read_text(path: Path) -> str:
    """Read a .txt or .vtt file and return normalized text."""

    if path.suffix.lower() not in SUPPORTED_EXTS:
        raise InputError(f"Unsupported input: {path} (only .txt or .vtt)")
    raw = path.read_text(encoding="utf-8", errors="ignore")
    if path.suffix.lower() == ".vtt":
        raw = clean_vtt(raw)
    return normalize_text(raw)


def slugify(text: str) -> str:
    """Create a filesystem-safe slug from text."""

    lowered = text.lower()
    slug = re.sub(r"[^a-z0-9_-]+", "-", lowered).strip("-")
    return slug or "item"


def parse_date_from_text(text: str) -> str | None:
    """Extract a YYYY-MM-DD date from text if present."""

    match = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", text)
    if not match:
        return None
    return match.group(1)


def timestamp_slug() -> str:
    """Return a timestamp string for filenames."""

    return datetime.now().strftime("%Y%m%d-%H%M%S")


def safe_copy_to_dir(src: Path, dest_dir: Path, prefix: str | None = None) -> IngestResult:
    """Copy a file into a directory without overwriting existing files."""

    ensure_dir(dest_dir)
    base = f"{prefix}-{src.name}" if prefix else src.name
    candidate = dest_dir / base
    if candidate.exists():
        candidate = dest_dir / f"{src.stem}-{timestamp_slug()}{src.suffix}"
    copied = Path(shutil.copy2(src, candidate))
    return IngestResult(source=src, copied_to=copied)


def format_bullets(items: Iterable[str]) -> str:
    """Format a list of items as markdown bullets."""

    items_list = list(items)
    if not items_list:
        return "- (sin elementos)"
    return "\n".join(f"- {item}" for item in items_list)
