"""Command-line interface for the resumidor pipeline."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from .io_utils import InputError
from .pipeline import ingest_file, run_pipeline, summarize_file


def _add_common_summary_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--platform", choices=["platzi", "youtube", "tiktok", "generic"], default=None)
    parser.add_argument("--title", help="Override inferred title")
    parser.add_argument("--date", help="Override inferred date (YYYY-MM-DD)")
    parser.add_argument("--outdir", default="data/out", help="Output directory")
    parser.add_argument(
        "--template",
        default="templates/notebooklm-template.md",
        help="Markdown template path",
    )


def cmd_ingest(args: argparse.Namespace) -> int:
    result = ingest_file(Path(args.input).expanduser().resolve(), Path(args.inbox).expanduser().resolve())
    print(f"Ingested: {result.copied_to}")
    return 0


def cmd_summarize(args: argparse.Namespace) -> int:
    result = summarize_file(
        Path(args.input).expanduser().resolve(),
        platform=args.platform,
        title=args.title,
        date=args.date,
        out_dir=Path(args.outdir).expanduser().resolve(),
        template_path=Path(args.template).expanduser().resolve(),
    )
    print(f"Summary created: {result.output_file}")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    result = run_pipeline(
        Path(args.input).expanduser().resolve(),
        inbox_dir=Path(args.inbox).expanduser().resolve(),
        out_dir=Path(args.outdir).expanduser().resolve(),
        template_path=Path(args.template).expanduser().resolve(),
        platform=args.platform,
        title=args.title,
        date=args.date,
    )
    print(f"Summary created: {result.output_file}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Resumidor multi-plataforma (local, stdlib)")
    subparsers = parser.add_subparsers(dest="command", required=True)

    ingest_parser = subparsers.add_parser("ingest", help="Copiar input a data/inbox")
    ingest_parser.add_argument("--input", required=True, help="Ruta de archivo .vtt o .txt")
    ingest_parser.add_argument("--inbox", default="data/inbox", help="Directorio inbox")
    ingest_parser.set_defaults(func=cmd_ingest)

    summarize_parser = subparsers.add_parser("summarize", help="Generar resumen markdown")
    summarize_parser.add_argument("--input", required=True, help="Ruta de archivo .vtt o .txt")
    _add_common_summary_args(summarize_parser)
    summarize_parser.set_defaults(func=cmd_summarize)

    run_parser = subparsers.add_parser("run", help="Ingest + resumen en un solo paso")
    run_parser.add_argument("--input", required=True, help="Ruta de archivo .vtt o .txt")
    run_parser.add_argument("--inbox", default="data/inbox", help="Directorio inbox")
    _add_common_summary_args(run_parser)
    run_parser.set_defaults(func=cmd_run)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        return args.func(args)
    except InputError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
