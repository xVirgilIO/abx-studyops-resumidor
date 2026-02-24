"""Pipeline orchestration for ingesting and summarizing transcripts."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from . import summarize
from .io_utils import (
    InputError,
    IngestResult,
    ensure_dir,
    format_bullets,
    read_text,
    safe_copy_to_dir,
    slugify,
)
from .types import SourceMetadata
from .sources import platzi, tiktok, youtube


@dataclass(frozen=True)
class PipelineResult:
    """Outputs from running the summarization pipeline."""

    output_file: Path
    metadata: SourceMetadata
    summary: summarize.Summary


def _default_metadata(path: Path) -> SourceMetadata:
    return SourceMetadata(
        platform="generic",
        title=path.stem,
        date=datetime.now().strftime("%Y-%m-%d"),
        source_file=str(path),
    )


def _infer_metadata(path: Path, platform: str | None) -> SourceMetadata:
    if platform == "platzi":
        return platzi.infer_metadata(path)
    if platform == "youtube":
        return youtube.infer_metadata(path)
    if platform == "tiktok":
        return tiktok.infer_metadata(path)
    return _default_metadata(path)


def _render_template(template: str, mapping: dict[str, str]) -> str:
    rendered = template
    for key, value in mapping.items():
        rendered = rendered.replace(f"{{{{{key}}}}}", value)
    return rendered


def ingest_file(input_path: Path, inbox_dir: Path) -> IngestResult:
    """Copy input file into the inbox directory."""

    if not input_path.exists():
        raise InputError(f"Input file not found: {input_path}")
    return safe_copy_to_dir(input_path, inbox_dir)


def summarize_file(
    source_path: Path,
    platform: str | None,
    title: str | None,
    date: str | None,
    out_dir: Path,
    template_path: Path,
) -> PipelineResult:
    """Summarize a transcript into a markdown file."""

    ensure_dir(out_dir)
    text = read_text(source_path)
    summary = summarize.summarize_text(text)

    inferred = _infer_metadata(source_path, platform)
    metadata = SourceMetadata(
        platform=platform or inferred.platform,
        title=title or inferred.title,
        date=date or inferred.date,
        source_file=str(source_path),
    )

    template = template_path.read_text(encoding="utf-8")
    mapping = {
        "platform": metadata.platform,
        "title": metadata.title,
        "date": metadata.date,
        "source_file": metadata.source_file,
        "keywords": ", ".join(summary.keywords) or "(sin keywords)",
        "key_points": format_bullets(summary.key_points),
        "action_items": format_bullets(summary.action_items),
        "short_summary": summary.short_summary,
    }
    rendered = _render_template(template, mapping)

    slug = f"{metadata.platform}-{metadata.title}".strip()
    filename = f"{datetime.now().strftime('%Y%m%d')}-{slugify(slug)}.md"
    output_file = out_dir / filename
    output_file.write_text(rendered, encoding="utf-8")

    return PipelineResult(output_file=output_file, metadata=metadata, summary=summary)


def run_pipeline(
    input_path: Path,
    inbox_dir: Path,
    out_dir: Path,
    template_path: Path,
    platform: str | None = None,
    title: str | None = None,
    date: str | None = None,
) -> PipelineResult:
    """Ingest and summarize in a single step."""

    ingest_result = ingest_file(input_path, inbox_dir)
    return summarize_file(
        ingest_result.copied_to,
        platform=platform,
        title=title,
        date=date,
        out_dir=out_dir,
        template_path=template_path,
    )
