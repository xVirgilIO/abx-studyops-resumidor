#!/usr/bin/env python3
"""Legacy wrapper for the new abx_resumidor CLI.

Uso (compatibilidad):
  python3 src/resumidor.py --input data/inbox/clase.vtt --curso "Ruta Desarrollo" --clase "Día 1"
"""

from __future__ import annotations

import argparse
from pathlib import Path

from abx_resumidor.pipeline import summarize_file


def main() -> None:
    parser = argparse.ArgumentParser(description="Wrapper legacy del resumidor")
    parser.add_argument("--input", required=True, help="Ruta de archivo .vtt o .txt")
    parser.add_argument("--curso", required=True, help="Nombre de curso o ruta")
    parser.add_argument("--clase", required=True, help="Nombre de la clase")
    parser.add_argument("--outdir", default="data/out", help="Directorio de salida")
    parser.add_argument(
        "--template",
        default="templates/notebooklm-template.md",
        help="Plantilla markdown",
    )
    args = parser.parse_args()

    title = f"{args.curso} - {args.clase}"
    result = summarize_file(
        Path(args.input).expanduser().resolve(),
        platform="platzi",
        title=title,
        date=None,
        out_dir=Path(args.outdir).expanduser().resolve(),
        template_path=Path(args.template).expanduser().resolve(),
    )

    print(f"✅ Resumen generado: {result.output_file}")


if __name__ == "__main__":
    main()
