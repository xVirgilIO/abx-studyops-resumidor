"""Summarization heuristics based on the standard library."""

from __future__ import annotations

from dataclasses import dataclass
import re
from collections import Counter
from typing import Iterable


STOPWORDS = {
    "de",
    "la",
    "el",
    "y",
    "en",
    "que",
    "a",
    "los",
    "las",
    "un",
    "una",
    "con",
    "para",
    "por",
    "se",
    "del",
    "al",
    "como",
    "es",
    "lo",
    "o",
    "si",
    "ya",
    "mas",
    "más",
    "pero",
    "su",
    "le",
    "ha",
    "me",
    "te",
    "mi",
    "tu",
    "sus",
    "esto",
    "esta",
    "este",
    "hay",
    "muy",
}


@dataclass(frozen=True)
class Summary:
    """Structured summary output."""

    keywords: list[str]
    key_points: list[str]
    action_items: list[str]
    short_summary: str


def split_sentences(text: str) -> list[str]:
    """Split text into sentences using a simple regex."""

    sentences = re.split(r"(?<=[.!?])\s+", text)
    cleaned = [s.strip() for s in sentences if len(s.strip()) > 20]
    return cleaned


def extract_keywords(text: str, n: int = 12) -> list[str]:
    """Extract top keywords based on frequency."""

    words = re.findall(r"[a-zA-ZáéíóúñÁÉÍÓÚÑ]{4,}", text.lower())
    words = [w for w in words if w not in STOPWORDS]
    return [w for w, _ in Counter(words).most_common(n)]


def pick_key_points(sentences: Iterable[str], k: int = 6) -> list[str]:
    """Pick key points from sentences using a simple heuristic."""

    patterns = re.compile(
        r"\b(es|son|significa|permite|importante|ejemplo|paso|primero|despues|después|luego|debes)\b",
        re.IGNORECASE,
    )
    ranked = sorted(
        sentences,
        key=lambda s: (len(s), bool(patterns.search(s))),
        reverse=True,
    )
    out: list[str] = []
    for sentence in ranked:
        if sentence not in out:
            out.append(sentence)
        if len(out) >= k:
            break
    return out


def default_action_items() -> list[str]:
    """Default action items when none are provided."""

    return [
        "Convertir el resumen en 3 tarjetas de repaso (Q/A).",
        "Crear 1 mini-ejercicio práctico con el tema principal.",
        "Registrar dudas para la siguiente clase.",
    ]


def summarize_text(text: str, max_keywords: int = 12, max_points: int = 6) -> Summary:
    """Generate a structured summary from raw text."""

    sentences = split_sentences(text)
    keywords = extract_keywords(text, n=max_keywords)
    key_points = pick_key_points(sentences, k=max_points)
    short_summary = " ".join(key_points[:3]) if key_points else "No se detectó suficiente contenido para resumir."
    return Summary(
        keywords=keywords,
        key_points=key_points,
        action_items=default_action_items(),
        short_summary=short_summary,
    )
