# Système de Génération de Prompts pour Images

Ce dossier contient le système de génération automatique de prompts pour les images des histoires, utilisant **LM Studio** pour créer des descriptions détaillées et artistiques.

## 📁 Structure des Fichiers

```
PromptsImages/
├── LMStudioClient.py       # Client pour communiquer avec LM Studio API
├── generate.py              # Script original (standalone)
├── generate_for_story.py   # Script d'intégration avec Flask
└── README.md               # Cette documentation
```

## 🔧 Configuration Requise

### 1. LM Studio
- **Installation**: Télécharger depuis [lmstudio.ai](https://lmstudio.ai)
- **Modèle requis**: `qwen2.5:latest` (ou modifier `MODEL_NAME` dans les scripts)
- **API locale**: Doit tourner sur `http://127.0.0.1:1234/v1`

### 2. Lancer LM Studio
1. Ouvrir LM Studio
2. Charger le modèle `qwen2.5:latest`
3. Démarrer le serveur local (onglet "Local Server")
4. Vérifier que l'API est accessible sur le port 1234

## 🚀 Utilisation

### Via l'Application Flask (Méthode Intégrée)

L'application utilise automatiquement le système de génération de prompts:

1. Créer une histoire via l'interface web
2. Cliquer sur **"Générer les images"** dans la liste des histoires
3. Le système va:
   - ✅ Analyser l'histoire avec LM Studio
   - ✅ Extraire les personnages principaux
   - ✅ Générer des prompts détaillés pour chaque page
   - ✅ Sauvegarder dans `Comfy/prompts/prompts.json`
   - ✅ Lancer ComfyUI pour générer les images

### Via Script Standalone (pour tests)

```bash
# Depuis le dossier PromptsImages
python generate.py
```

Nécessite un fichier `story.txt` dans le même dossier.

## 📊 Format de Sortie

Le script génère un fichier JSON compatible avec ComfyUI:

```json
[
  {
    "Personnage": "Story_<ID>",
    "POSITIVE": "Description globale du style artistique",
    "NEGATIVE": "ngtvH, ngtv, ngtvB",
    "POSITIVE_Img1": "Prompt détaillé page 1...",
    "NEGATIVE_Img1": "ngtvH, ngtv, ngtvB",
    "POSITIVE_Img2": "Prompt détaillé page 2...",
    "NEGATIVE_Img2": "ngtvH, ngtv, ngtvB",
    ...
  }
]
```

## 🔄 Flux de Génération

```
Flask App (stories.py)
    ↓
    ├─→ Récupère l'histoire depuis la DB
    ├─→ Appelle generate_for_story.py
    │       ↓
    │       ├─→ Parse les pages JSON
    │       ├─→ Extrait les personnages (LM Studio)
    │       ├─→ Génère metadata globale (LM Studio)
    │       ├─→ Génère prompt pour chaque page (LM Studio)
    │       └─→ Sauvegarde dans prompts.json
    │
    └─→ Lance ComfyUI (run-mac.command)
            ↓
            └─→ ComfyUI génère les images
```

## ⚙️ Paramètres Personnalisables

### Dans `generate_for_story.py`:

```python
MODEL_NAME = "qwen2.5:latest"        # Modèle LM Studio
DEFAULT_NEGATIVE = "ngtvH, ngtv, ngtvB"  # Prompts négatifs
```

### Dans `LMStudioClient.py`:

```python
base_url = "http://127.0.0.1:1234/v1"  # URL de l'API LM Studio
```

## 🛡️ Gestion des Erreurs

Le système inclut un **fallback automatique**:

- ✅ Si LM Studio est disponible → Génère des prompts AI détaillés
- ⚠️ Si LM Studio n'est pas disponible → Utilise des prompts simples basés sur le texte

Les erreurs sont loguées dans la console Flask et des messages flash sont affichés à l'utilisateur.

## 🎨 Caractéristiques des Prompts Générés

### Prompts AI (avec LM Studio):
- **Analyse contextuelle** des personnages et scènes
- **Descriptions détaillées** incluant:
  - Apparence des personnages
  - Actions et émotions
  - Environnement et ambiance
  - Éclairage et couleurs
  - Style artistique adapté

### Prompts Fallback (sans LM Studio):
- Utilise directement le texte de la page
- Ajoute des tags de style prédéfinis
- Compatible avec ComfyUI

## 🔗 Intégration avec Comfy

Le fichier `prompts.json` généré est lu par:
- `Comfy/prompts/prompts.json` ← Fichier de sortie
- `Comfy/run-mac.command` ← Script qui lance tout
- ComfyUI ← Génération des images

## 📝 Notes Importantes

1. **LM Studio doit être lancé** avant de générer des images
2. Le modèle `qwen2.5:latest` doit être **chargé** dans LM Studio
3. Le fichier `prompts.json` est **écrasé** à chaque nouvelle génération
4. Les prompts sont générés en **anglais** pour compatibilité avec Stable Diffusion
5. Maximum **6 pages** par histoire

## 🐛 Debugging

### LM Studio ne répond pas:
```bash
# Vérifier que l'API est accessible
curl http://127.0.0.1:1234/v1/models
```

### Erreurs de génération:
- Vérifier les logs Flask dans la console
- Vérifier que le modèle est chargé dans LM Studio
- Vérifier que le fichier `generate_for_story.py` est présent

### Prompts de mauvaise qualité:
- Ajuster la `temperature` dans les appels `client.chat()`
- Modifier les prompts système dans `generate_for_story.py`
- Essayer un modèle différent dans LM Studio

## 📚 Ressources

- [LM Studio Documentation](https://lmstudio.ai/docs)
- [ComfyUI Documentation](https://github.com/comfyanonymous/ComfyUI)
- [Stable Diffusion Prompting Guide](https://stable-diffusion-art.com/prompt-guide/)
