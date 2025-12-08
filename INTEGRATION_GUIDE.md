# 🔗 Guide d'Intégration - Système de Génération d'Images

Ce guide explique comment le système de génération d'images est intégré et comment le modifier.

## 📋 Vue d'Ensemble

Le système est composé de **3 composants principaux** qui communiquent ensemble:

1. **Flask App** (`app/routes/stories.py`) - Point d'entrée utilisateur
2. **PromptsImages** - Génération de prompts IA avec LM Studio
3. **Comfy** - Génération d'images avec ComfyUI

## 🔄 Flux Détaillé

### Étape 1: Utilisateur clique sur "Générer les images"

**Fichier**: `app/templates/stories/list.html`

```html
<a href="{{ url_for('stories.generate_images', story_id=story.id) }}"
   class="btn btn-secondary">
    Générer les images
</a>
```

### Étape 2: Route Flask est appelée

**Fichier**: `app/routes/stories.py` (ligne 156-244)

```python
@bp.route('/story/<int:story_id>/generate-images')
@login_required
def generate_images(story_id):
    # 1. Récupère l'histoire
    story = Story.query.get_or_404(story_id)

    # 2. Vérifie les permissions
    if story.user_id != current_user.id:
        abort(403)

    # 3. Import du générateur de prompts
    from generate_for_story import generate_prompts_json

    # 4. Génère les prompts AI
    success = generate_prompts_json(
        story.ai_response,  # JSON de l'histoire
        story_id,           # ID pour tracking
        prompts_output_path # Chemin de sortie
    )

    # 5. Lance ComfyUI
    subprocess.Popen(['bash', script_path], ...)
```

### Étape 3: Génération des prompts IA

**Fichier**: `PromptsImages/generate_for_story.py`

```python
def generate_prompts_json(story_json, story_id, output_path):
    # A. Parse le JSON
    pages = parse_story_pages(story_json)

    # B. Extrait les personnages avec LM Studio
    characters = extract_characters(pages)

    # C. Génère metadata globale
    global_meta = generate_global_metadata(pages)

    # D. Pour chaque page, génère un prompt détaillé
    for page in pages:
        prompt = generate_prompt_for_page(
            page_text=page['text'],
            page_index=i,
            characters=characters
        )
        result[f"POSITIVE_Img{i}"] = prompt["positive"]

    # E. Sauvegarde dans prompts.json
    with open(output_path, 'w') as f:
        json.dump([result], f)
```

### Étape 4: LM Studio génère les descriptions

**Fichier**: `PromptsImages/LMStudioClient.py`

```python
class LMStudioClient:
    def chat(self, model, messages, temperature, max_tokens):
        # Appelle l'API locale LM Studio
        response = requests.post(
            "http://127.0.0.1:1234/v1/chat/completions",
            json={
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
        )
        return response.json()["choices"][0]["message"]["content"]
```

**Exemple de prompts système**:

```python
system_prompt = """
You are an expert art director for children's storybooks.
Your goal is to write HIGHLY DETAILED, RICH, and VISUAL Stable Diffusion prompts.

Output format:
POSITIVE: <detailed scene description>
NEGATIVE: <keywords to avoid>
"""

user_prompt = f"""
Page text: "{page_text}"
Characters: {characters}

Generate a vivid, artistic prompt describing this scene.
"""
```

### Étape 5: Fichier prompts.json créé

**Fichier**: `Comfy/prompts/prompts.json`

```json
[
  {
    "Personnage": "Story_42",
    "POSITIVE": "children's storybook illustration, colorful, friendly, magical",
    "NEGATIVE": "ngtvH, ngtv, ngtvB",
    "POSITIVE_Img1": "A brave young knight with shining armor stands in a sunlit meadow, surrounded by colorful wildflowers swaying in the gentle breeze. The sky is painted with soft pastels of pink and orange as the sun sets behind distant mountains. The knight's face shows determination and kindness, his hand resting on the hilt of his sword. Small butterflies dance around him, creating a sense of peace and wonder.",
    "NEGATIVE_Img1": "ngtvH, ngtv, ngtvB",
    "POSITIVE_Img2": "Deep in an enchanted forest, ancient trees with twisted trunks reach toward a canopy glowing with magical fireflies...",
    "NEGATIVE_Img2": "ngtvH, ngtv, ngtvB"
  }
]
```

### Étape 6: ComfyUI génère les images

**Fichier**: `Comfy/run-mac.command`

Ce script bash:
1. Lance le serveur ComfyUI
2. Lit `prompts/prompts.json`
3. Envoie les prompts à Stable Diffusion
4. Sauvegarde les images générées

## 🛠️ Personnalisation

### Modifier les prompts générés

**Fichier**: `PromptsImages/generate_for_story.py`

```python
# Ligne 60-73: Modifier le prompt système
system_prompt = """
Votre instruction personnalisée ici...
Vous pouvez:
- Changer le style artistique
- Ajouter des contraintes visuelles
- Définir l'atmosphère générale
"""

# Ligne 238-239: Modifier les paramètres de génération
DEFAULT_NEGATIVE = "ngtvH, ngtv, ngtvB, vos_exclusions"
```

### Changer le modèle LM Studio

**Fichier**: `PromptsImages/generate_for_story.py`

```python
# Ligne 11
MODEL_NAME = "votre-modele:version"  # Ex: "llama-3:latest"
```

### Ajuster la créativité

```python
# Ligne 98: Pour extraction de personnages
temperature=0.1  # Plus bas = plus précis

# Ligne 142: Pour metadata globale
temperature=0.3  # Équilibré

# Ligne 98: Pour prompts de pages
temperature=0.7  # Plus haut = plus créatif
```

### Modifier le format de sortie

**Fichier**: `PromptsImages/generate_for_story.py`, fonction `generate_prompts_json()`

```python
# Ligne 172-185: Personnaliser la structure JSON
result = {
    "Personnage": f"CustomPrefix_{story_id}",
    "POSITIVE": global_meta["POSITIVE"] + ", vos_tags_custom",
    "NEGATIVE": DEFAULT_NEGATIVE,
    "custom_field": "custom_value"  # Ajouter vos propres champs
}

# Pour chaque page
result[f"POSITIVE_Img{i}"] = prompts["positive"] + ", lora:VotreLoRA:1"
result[f"custom_page_data_{i}"] = "votre_donnée"
```

## 🔧 Ajouter une nouvelle fonctionnalité

### Exemple: Ajouter des styles prédéfinis

1. **Dans `generate_for_story.py`**, ajouter:

```python
STYLE_PRESETS = {
    "realistic": "photorealistic, detailed, 4k, professional photography",
    "cartoon": "cartoon style, cel-shaded, vibrant colors, simplified forms",
    "watercolor": "watercolor painting, soft edges, flowing colors, artistic",
    "anime": "anime style, manga art, expressive eyes, dynamic poses"
}

def apply_style_preset(prompt: str, style: str = "cartoon") -> str:
    """Ajoute un preset de style au prompt"""
    style_tags = STYLE_PRESETS.get(style, STYLE_PRESETS["cartoon"])
    return f"{prompt}, {style_tags}"
```

2. **Dans `stories.py`**, passer le style:

```python
# Récupérer le style depuis les detected_styles de l'histoire
detected_styles = story.detected_styles or "cartoon"
style_to_use = detected_styles.split(',')[0].lower()

# Passer en paramètre (modifier la signature de generate_prompts_json)
success = generate_prompts_json(
    story.ai_response,
    story_id,
    prompts_output_path,
    style=style_to_use  # Nouveau paramètre
)
```

### Exemple: Ajouter une vérification de qualité

```python
def validate_prompt(prompt: str) -> bool:
    """Vérifie qu'un prompt est valide"""
    min_length = 50
    max_length = 500

    if len(prompt) < min_length:
        print(f"⚠️ Warning: Prompt too short ({len(prompt)} chars)")
        return False

    if len(prompt) > max_length:
        print(f"⚠️ Warning: Prompt too long ({len(prompt)} chars)")
        return False

    # Vérifier la présence de mots-clés requis
    required_keywords = ["children", "storybook", "colorful"]
    if not any(keyword in prompt.lower() for keyword in required_keywords):
        print(f"⚠️ Warning: Missing required keywords")
        return False

    return True

# Utiliser dans generate_prompt_for_page()
positive_text = pos_match.group(1).strip() if pos_match else out
if not validate_prompt(positive_text):
    # Ajouter des keywords par défaut
    positive_text += ", children's storybook art, colorful illustration"
```

## 📊 Monitoring et Debugging

### Activer les logs détaillés

**Fichier**: `PromptsImages/generate_for_story.py`

```python
import logging

# Ajouter en haut du fichier
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Dans les fonctions
logger.debug(f"Processing page {i}: {page_text[:50]}...")
logger.info(f"Generated prompt for page {i}")
logger.error(f"Failed to generate prompt: {e}")
```

### Sauvegarder les prompts pour analyse

```python
# Après génération, sauvegarder une copie horodatée
import shutil
from datetime import datetime

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_path = f"Comfy/prompts/backup/prompts_{story_id}_{timestamp}.json"
shutil.copy(output_path, backup_path)
```

### Mesurer les performances

```python
import time

def generate_prompts_json(story_json, story_id, output_path):
    start_time = time.time()

    # ... votre code ...

    elapsed = time.time() - start_time
    print(f"⏱️ Total generation time: {elapsed:.2f}s")
    print(f"📊 Average time per page: {elapsed/len(pages):.2f}s")
```

## 🧪 Tests

### Tester sans LM Studio

```python
# Dans generate_for_story.py, ajouter un mode test
TEST_MODE = False  # Passer à True pour tester

def generate_prompt_for_page(page_text, page_index, characters):
    if TEST_MODE:
        return {
            "positive": f"Test prompt for page {page_index}: {page_text[:50]}...",
            "negative": DEFAULT_NEGATIVE
        }
    # ... code normal ...
```

### Tester avec une histoire de démonstration

```bash
cd PromptsImages
python -c "
from generate_for_story import generate_prompts_json
import json

test_story = json.dumps([
    {'page': 1, 'text': 'Il était une fois un brave chevalier...'},
    {'page': 2, 'text': 'Il partit en quête d\'aventure...'}
])

generate_prompts_json(test_story, 999, 'test_output.json')
"
```

## 🚀 Optimisations Possibles

1. **Cache LM Studio**: Sauvegarder les prompts générés pour éviter de régénérer
2. **Traitement parallèle**: Générer les prompts de plusieurs pages en parallèle
3. **Fine-tuning**: Entraîner un modèle spécialisé pour les prompts de livres d'enfants
4. **Templates**: Créer des templates de prompts réutilisables
5. **Batch processing**: Traiter plusieurs histoires d'un coup

## 📞 Support

Pour toute question sur l'intégration:
- Consulter les logs Flask dans la console
- Vérifier que LM Studio répond: `curl http://127.0.0.1:1234/v1/models`
- Lire [PromptsImages/README.md](PromptsImages/README.md) pour plus de détails
