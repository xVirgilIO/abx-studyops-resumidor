"""Shared data structures for the resumidor pipeline."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SourceMetadata:
    """Metadata inferred from a source file."""

    platform: str
    title: str
    date: str
    source_file: str
