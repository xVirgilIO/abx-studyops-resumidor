# platzi-resumidor

Pipeline local en Python para convertir captions/transcripciones de clases en resumen `.md`.

## Reglas que cumple
- Sin instalaciones globales de librerías Python.
- Todo en carpeta personal: `/home/abautixta/Dev/platzi-resumidor`.
- Salida en Markdown para llevar a NotebookLM.

## Estructura
- `src/resumidor.py` -> script principal
- `data/inbox/` -> entra `.vtt` o `.txt`
- `data/out/` -> sale `.md`

## Crear entorno virtual
En esta máquina falta el módulo de venv (`python3.12-venv`).
Cuando lo autorices, ejecutar:

```bash
sudo apt update
sudo apt install -y python3.12-venv
cd /home/abautixta/Dev/platzi-resumidor
python3 -m venv .venv
source .venv/bin/activate
```

> El script actual usa solo librería estándar, así que también corre sin instalar paquetes.

## Uso rápido
```bash
cd /home/abautixta/Dev/platzi-resumidor
python3 src/resumidor.py \
  --input data/inbox/clase.vtt \
  --curso "Ruta Desarrollo" \
  --clase "Clase 01 - Introducción"
```

## Flujo sugerido diario (1 hora)
1. Sacar captions de la clase (`.vtt` o copiar transcripción a `.txt`).
2. Guardar archivo en `data/inbox/`.
3. Ejecutar el script.
4. Subir el `.md` generado desde `data/out/` a NotebookLM.
