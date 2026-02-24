# platzi-resumidor

Pipeline local en Python (stdlib) para convertir captions/transcripciones en resumen `.md`, multi-plataforma.

## Reglas que cumple
- Sin instalaciones globales de librerías Python.
- Solo librería estándar (Python 3.12 compatible).
- Sin scraping autenticado ni APIs privadas.
- Salida en Markdown para NotebookLM.

## Estructura
- `src/abx_resumidor/` -> paquete principal (pipeline + CLI)
- `src/resumidor.py` -> wrapper legacy compatible
- `data/inbox/` -> entrada `.vtt` o `.txt`
- `data/out/` -> salida `.md`
- `templates/notebooklm-template.md` -> plantilla de salida
- `scripts/smoke.sh` -> smoke test

## Uso rápido (CLI)
```bash
cd /home/abautixta/Dev/platzi-resumidor
PYTHONPATH=src python3 -m abx_resumidor.cli run \
  --input data/inbox/platzi-sample-2026-02-24.vtt \
  --platform platzi
```

## Subcomandos
- `ingest`: copia archivos a `data/inbox` sin sobrescribir.
- `summarize`: genera el `.md` desde un archivo ya en inbox.
- `run`: ingest + resumen en un solo paso.

Ejemplo:
```bash
PYTHONPATH=src python3 -m abx_resumidor.cli summarize \
  --input data/inbox/youtube-sample-2026-02-24.txt \
  --platform youtube \
  --title "Resumen YouTube" \
  --date 2026-02-24
```

## Formato de salida
La salida sigue esta estructura:
- Metadata: `platform`, `title`, `date`, `source_file`
- `keywords`, `key_points`, `action_items`

La plantilla vive en `templates/notebooklm-template.md`.

## Flujo sugerido diario (1 hora)
1. Exportar captions o transcripción (`.vtt` o `.txt`).
2. Guardar archivo en `data/inbox/`.
3. Ejecutar `run` con la plataforma correspondiente.
4. Subir el `.md` generado desde `data/out/` a NotebookLM.

## Wrapper legacy
El script viejo sigue funcionando:
```bash
python3 src/resumidor.py \
  --input data/inbox/platzi-sample-2026-02-24.vtt \
  --curso "Ruta Desarrollo" \
  --clase "Clase 01"
```

## Smoke test (2026-02-24)
Comando:
```bash
scripts/smoke.sh
```
Salida observada:
```text
Running smoke tests...
Summary created: /home/abautixta/Dev/platzi-resumidor/data/out/20260224-platzi-patrones-de-dise-o.md
Summary created: /home/abautixta/Dev/platzi-resumidor/data/out/20260224-youtube-sample-20260224-120312.md
Latest outputs:
20260224-youtube-sample-20260224-120312.md
20260224-platzi-patrones-de-dise-o.md
20260224-demo-html.md
```
