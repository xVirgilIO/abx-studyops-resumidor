"""Metadata inference for TikTok exports."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import re

from ..io_utils import parse_date_from_text
from ..types import SourceMetadata


PLATFORM = "tiktok"


def infer_metadata(path: Path) -> SourceMetadata:
    """Infer metadata from a TikTok-exported filename."""

    stem = path.stem
    date = parse_date_from_text(stem) or datetime.now().strftime("%Y-%m-%d")
    title = _clean_title(stem)
    return SourceMetadata(
        platform=PLATFORM,
        title=title,
        date=date,
        source_file=str(path),
    )


def _clean_title(stem: str) -> str:
    title = re.sub(r"\b(20\d{2}-\d{2}-\d{2})\b", "", stem)
    title = re.sub(r"\b(tiktok|tt)\b", "", title, flags=re.IGNORECASE)
    title = re.sub(r"[_\-]+", " ", title)
    title = re.sub(r"\s+", " ", title).strip()
    return title or "Clip sin título"
