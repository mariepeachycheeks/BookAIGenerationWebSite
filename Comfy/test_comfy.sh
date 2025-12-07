#!/bin/bash
# Script de test pour ComfyUI

cd "$(dirname "$0")"

echo "=== Test ComfyUI ==="
echo "1. Vérification de l'API ComfyUI..."

# Test port 8000
if curl -s "http://127.0.0.1:8000/system_stats" >/dev/null 2>&1; then
    echo "✓ ComfyUI répond sur le port 8000"
    PORT=8000
elif curl -s "http://127.0.0.1:8188/system_stats" >/dev/null 2>&1; then
    echo "✓ ComfyUI répond sur le port 8188"
    PORT=8188
else
    echo "✗ ComfyUI ne répond sur aucun port (8000 ou 8188)"
    echo ""
    echo "Action: Lancez ComfyUI manuellement et réessayez"
    exit 1
fi

echo ""
echo "2. Vérification du fichier prompts.json..."
if [ -f "./prompts/prompts.json" ]; then
    echo "✓ prompts.json trouvé"
    cat ./prompts/prompts.json | head -10
else
    echo "✗ prompts.json non trouvé"
    exit 1
fi

echo ""
echo "3. Lancement du script Python..."
python3 "./scripts/FairyTailes.py" \
  --workflow1 "./workflows/GenIm1.json" \
  --workflow2 "./workflows/GenIm2.json" \
  --prompts-file "./prompts/prompts.json" \
  --out "$HOME/Documents/ComfyUI/output"

echo ""
echo "=== Terminé ==="
