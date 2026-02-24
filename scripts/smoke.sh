#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

export PYTHONPATH="$ROOT/src"

SMOKE_INBOX="/tmp/abx-resumidor-inbox"
mkdir -p "$SMOKE_INBOX"

echo "Running smoke tests..."
python3 -m abx_resumidor.cli summarize \
  --input data/inbox/platzi-sample-2026-02-24.vtt \
  --platform platzi \
  --title "Patrones de diseño" \
  --outdir data/out \
  --template templates/notebooklm-template.md

python3 -m abx_resumidor.cli run \
  --input data/inbox/youtube-sample-2026-02-24.txt \
  --platform youtube \
  --inbox "$SMOKE_INBOX" \
  --outdir data/out \
  --template templates/notebooklm-template.md

echo "Latest outputs:"
ls -1t data/out | head -n 3
