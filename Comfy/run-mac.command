#!/bin/bash
cd "$(dirname "$0")"

PORT=8000
APP="/Applications/ComfyUI.app/Contents/MacOS/ComfyUI"
BASE="$HOME/Documents/ComfyUI"
CFG="$HOME/Desktop/L3/fairyTailes/config/extra_models_config.yaml"

PROMPTS_FILE="./prompts/prompts.json"
[ ! -f "$PROMPTS_FILE" ] && PROMPTS_FILE="./prompts/prompts.txt"

LOG="$BASE/user/comfyui_desktop.log"
mkdir -p "$BASE/user" "$BASE/input" "$BASE/output"

# Si l'API répond déjà, on ne relance pas l'app
if ! curl -s "http://127.0.0.1:$PORT/system_stats" >/dev/null; then
  # Démarre ComfyUI Desktop détaché, sortie dans un fichier log (pas sur stdout)
  nohup "$APP" \
    --listen 127.0.0.1 --port "$PORT" \
    --base-directory "$BASE" \
    --user-directory "$BASE/user" \
    --input-directory "$BASE/input" \
    --output-directory "$BASE/output" \
    --extra-model-paths-config "$CFG" \
    > "$LOG" 2>&1 &
  # petite pause initiale
  sleep 2
fi

# Attend l’API
for i in {1..200}; do
  curl -s "http://127.0.0.1:$PORT/system_stats" >/dev/null && break
  sleep 0.5
done

# Chaînage GenIm1 -> GenIm2 pour toutes les entrées du fichier de prompts
python3 "./scripts/FairyTailes.py" \
  --workflow1 "./workflows/GenIm1.json" \
  --workflow2 "./workflows/GenIm2.json" \
  --prompts-file "$PROMPTS_FILE" \
  --out "$BASE/output"
