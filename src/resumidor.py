#!/usr/bin/env python3
"""Resumidor de clases (captions/transcripción -> markdown).

Uso:
  python3 src/resumidor.py --input data/inbox/clase.vtt --curso "Ruta Desarrollo" --clase "Día 1"
"""

from __future__ import annotations

import argparse
import re
from collections import Counter
from datetime import datetime
from pathlib import Path


STOPWORDS = {
    "de", "la", "el", "y", "en", "que", "a", "los", "las", "un", "una", "con", "para",
    "por", "se", "del", "al", "como", "es", "lo", "o", "si", "ya", "más", "pero", "su",
    "le", "ha", "me", "te", "mi", "tu", "sus", "esto", "esta", "este", "hay", "muy",
}


def read_text(path: Path) -> str:
    raw = path.read_text(encoding="utf-8", errors="ignore")
    if path.suffix.lower() == ".vtt":
        raw = clean_vtt(raw)
    return normalize(raw)


def clean_vtt(vtt: str) -> str:
    lines = []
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


def normalize(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def split_sentences(text: str) -> list[str]:
    sents = re.split(r"(?<=[.!?])\s+", text)
    return [s.strip() for s in sents if len(s.strip()) > 20]


def top_keywords(text: str, n: int = 12) -> list[str]:
    words = re.findall(r"[a-zA-ZáéíóúñÁÉÍÓÚÑ]{4,}", text.lower())
    words = [w for w in words if w not in STOPWORDS]
    return [w for w, _ in Counter(words).most_common(n)]


def pick_key_points(sentences: list[str], k: int = 6) -> list[str]:
    if not sentences:
        return []
    # Heurística simple: mezcla de longitud y presencia de verbos/patrones explicativos.
    patterns = re.compile(r"\b(es|son|significa|permite|importante|ejemplo|paso|primero|después|luego|debes)\b", re.IGNORECASE)
    ranked = sorted(
        sentences,
        key=lambda s: (len(s), bool(patterns.search(s))),
        reverse=True,
    )
    out = []
    for s in ranked:
        if s not in out:
            out.append(s)
        if len(out) >= k:
            break
    return out


def make_markdown(curso: str, clase: str, fuente: Path, text: str) -> str:
    sents = split_sentences(text)
    keywords = top_keywords(text)
    points = pick_key_points(sents)
    short_summary = " ".join(points[:3]) if points else "No se detectó suficiente contenido para resumir."

    bullets = "\n".join(f"- {p}" for p in points) if points else "- (sin puntos detectados)"
    kws = ", ".join(keywords) if keywords else "(sin keywords)"

    return f"""# Resumen de clase\n\n- **Curso/Ruta:** {curso}\n- **Clase:** {clase}\n- **Fuente:** `{fuente}`\n- **Fecha:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n## Resumen ejecutivo\n{short_summary}\n\n## Puntos clave\n{bullets}\n\n## Palabras clave\n{kws}\n\n## Próximas acciones sugeridas\n- Convertir este resumen en 3 tarjetas de repaso (Q/A).\n- Crear 1 mini-ejercicio práctico con el tema principal.\n- Registrar dudas para la siguiente clase.\n"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Genera resumen markdown desde captions/transcripción")
    parser.add_argument("--input", required=True, help="Ruta de archivo .vtt o .txt")
    parser.add_argument("--curso", required=True, help="Nombre de curso o ruta")
    parser.add_argument("--clase", required=True, help="Nombre de la clase")
    parser.add_argument("--outdir", default="data/out", help="Directorio de salida")
    args = parser.parse_args()

    in_path = Path(args.input).expanduser().resolve()
    outdir = Path(args.outdir).expanduser().resolve()
    outdir.mkdir(parents=True, exist_ok=True)

    text = read_text(in_path)
    md = make_markdown(args.curso, args.clase, in_path, text)

    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", args.clase.lower()).strip("-") or "clase"
    out_file = outdir / f"{datetime.now().strftime('%Y%m%d')}-{slug}.md"
    out_file.write_text(md, encoding="utf-8")

    print(f"✅ Resumen generado: {out_file}")


if __name__ == "__main__":
    main()
