# 📚 Fairytailes - Générateur d'Histoires Illustrées pour Enfants

Application web Flask qui génère automatiquement des histoires personnalisées pour enfants avec illustrations et narration audio, en utilisant l'IA.

## ✨ Fonctionnalités

- 🎨 **Génération d'histoires** personnalisées avec IA
- 🖼️ **Génération d'images** via ComfyUI + Stable Diffusion
- 🎙️ **Narration audio** avec voix personnalisée (enregistrement et clonage)
- 📖 **Interface livre interactif** avec effet de page tournée
- 👤 **Gestion utilisateurs** (authentification, profils)
- 💾 **Sauvegarde** et historique des histoires
- 🌍 **Multilingue** (Français, Anglais, Espagnol)
- 🎯 **Paramètres personnalisables** (âge, nombre de pages, style)

## 🏗️ Architecture du Projet

```
fairytailes/
├── app/                          # Application Flask
│   ├── models/                   # Modèles de base de données
│   │   ├── user.py              # Modèle utilisateur
│   │   ├── story.py             # Modèle histoire
│   │   └── voice_recording.py   # Modèle enregistrement vocal
│   ├── routes/                   # Routes Flask
│   │   ├── auth.py              # Authentification
│   │   ├── main.py              # Page d'accueil
│   │   └── stories.py           # Gestion des histoires
│   ├── static/                   # Fichiers statiques
│   │   ├── css/                 # Styles
│   │   ├── js/                  # Scripts JavaScript
│   │   ├── voice_input/         # Enregistrements vocaux
│   │   └── output_audio/        # Audio générés
│   └── templates/                # Templates Jinja2
│       ├── auth/                # Templates auth
│       └── stories/             # Templates histoires
├── PromptsImages/                # Génération de prompts IA
│   ├── LMStudioClient.py        # Client LM Studio
│   ├── generate.py              # Script standalone
│   └── generate_for_story.py    # Intégration Flask
├── Comfy/                        # ComfyUI pour images
│   ├── prompts/                 # Prompts générés
│   │   └── prompts.json         # Fichier de prompts actif
│   └── run-mac.command          # Script de lancement
└── instance/                     # Base de données
    └── fairytales.db            # SQLite database
```

## 🚀 Installation

### Prérequis

- Python 3.8+
- Node.js (pour certains outils)
- [LM Studio](https://lmstudio.ai) (pour génération de prompts IA)
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) (pour génération d'images)

### Installation des dépendances

```bash
# Cloner le projet
git clone https://forge.univ-lyon1.fr/p2309390/fairytailes.git
cd fairytailes

# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate

# Installer les dépendances Python
pip install -r requirements.txt
```

### Configuration

1. **Base de données**: Créée automatiquement au premier lancement
2. **LM Studio**:
   - Télécharger et installer LM Studio
   - Charger le modèle `qwen2.5:latest`
   - Démarrer le serveur local (port 1234)
3. **ComfyUI**: Installer selon la documentation officielle

## 🎮 Utilisation

### Lancer l'application

```bash
# Activer l'environnement virtuel
source venv/bin/activate

# Lancer l'application Flask
python run.py
```

L'application sera accessible sur `http://127.0.0.1:5000`

### Créer une histoire

1. **S'inscrire/Se connecter**
2. **Configurer les paramètres**:
   - Âge de l'enfant (3-18 ans)
   - Langue (FR/EN/ES)
   - Nombre de pages (1-6)
   - Voix de narration
3. **Écrire le prompt**: Description de l'histoire souhaitée
4. **Générer**: L'IA crée l'histoire avec structure narrative
5. **Générer les images**: ComfyUI + LM Studio créent les illustrations
6. **Écouter**: Narration audio avec la voix choisie

## 🎨 Flux de Génération d'Images

```
┌─────────────────────────────────────────────────────────────┐
│                    Utilisateur                              │
│              (Clique "Générer les images")                  │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                Flask Route (stories.py)                     │
│  • Récupère l'histoire depuis la base de données           │
│  • Vérifie les permissions utilisateur                     │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│         PromptsImages/generate_for_story.py                 │
│  ┌───────────────────────────────────────────────────────┐  │
│  │ 1. Parse les pages JSON de l'histoire                │  │
│  │ 2. Appelle LM Studio pour extraire les personnages   │  │
│  │ 3. Génère metadata globale (style, personnage)       │  │
│  │ 4. Pour chaque page:                                 │  │
│  │    • Analyse le texte avec LM Studio                 │  │
│  │    • Crée un prompt Stable Diffusion détaillé        │  │
│  │    • Ajoute keywords artistiques                     │  │
│  │ 5. Sauvegarde dans prompts.json                      │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              Comfy/prompts/prompts.json                     │
│  {                                                          │
│    "Personnage": "Story_42",                               │
│    "POSITIVE": "children's storybook, colorful...",        │
│    "POSITIVE_Img1": "A brave young knight...",             │
│    "POSITIVE_Img2": "The magical forest...",               │
│    ...                                                     │
│  }                                                         │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              Comfy/run-mac.command                          │
│  • Lance ComfyUI                                           │
│  • Charge le workflow de génération                        │
│  • Lit prompts.json                                        │
│  • Lance Stable Diffusion pour chaque page                │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              Images Générées                                │
│  • Sauvegardées dans app/static/generated_images/          │
│  • Associées à l'histoire dans la base de données          │
│  • Affichées dans l'interface livre                        │
└─────────────────────────────────────────────────────────────┘
```

## 🔧 Composants Techniques

### Backend (Flask)
- **SQLAlchemy**: ORM pour la base de données
- **Flask-Login**: Gestion des sessions utilisateur
- **Werkzeug**: Hashage des mots de passe

### Frontend
- **Vanilla JavaScript**: Interactions dynamiques
- **CSS3**: Animations et effets (livre tournant)
- **HTML5 Audio**: Lecture de la narration

### IA et Génération
- **LM Studio**: Génération de prompts descriptifs
- **ComfyUI**: Pipeline de génération d'images
- **Stable Diffusion**: Modèle de génération d'images
- **Voice Cloning**: Narration personnalisée

### Base de Données

```sql
Users
├── id (PK)
├── username
├── email
├── password_hash
└── created_at

Stories
├── id (PK)
├── user_id (FK → Users)
├── text
├── ai_response (JSON)
├── age
├── language
├── nb_pages
├── detected_styles
└── created_at

VoiceRecordings
├── id (PK)
├── user_id (FK → Users)
├── name
├── filename
├── file_path
├── is_default
└── created_at
```

## 📝 Configuration Avancée

### Variables d'Environnement

Créer un fichier `.env`:

```env
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=votre_clé_secrète
DATABASE_URL=sqlite:///instance/fairytales.db
LM_STUDIO_URL=http://127.0.0.1:1234/v1
COMFYUI_PORT=8188
```

### Personnalisation des Prompts

Modifier `PromptsImages/generate_for_story.py`:

```python
MODEL_NAME = "qwen2.5:latest"        # Modèle LM Studio
DEFAULT_NEGATIVE = "ngtvH, ngtv, ngtvB"  # Prompts négatifs
```

### Styles de Génération

Les styles artistiques sont définis dans:
- `app/routes/stories.py`: Détection de styles
- `PromptsImages/generate_for_story.py`: Application aux prompts

## 🐛 Résolution de Problèmes

### LM Studio ne répond pas
```bash
# Vérifier que l'API est accessible
curl http://127.0.0.1:1234/v1/models
```

### Images non générées
- Vérifier que ComfyUI est lancé
- Vérifier les logs dans la console Flask
- Vérifier le fichier `Comfy/prompts/prompts.json`

### Audio ne fonctionne pas
- Vérifier les permissions microphone
- Vérifier les fichiers dans `app/static/voice_input/`
- Vérifier les enregistrements dans la base de données

## 📚 Documentation

- [PromptsImages/README.md](PromptsImages/README.md) - Système de génération de prompts
- [Comfy/README.md](Comfy/README.md) - Configuration ComfyUI (si existe)

## 🤝 Contribution

Pour contribuer au projet:

1. Fork le projet
2. Créer une branche (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📄 Licence

Ce projet est sous licence [à définir].

## 👥 Équipe

Projet réalisé dans le cadre de L3 Informatique - Université Lyon 1

## 🔗 Liens Utiles

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [ComfyUI GitHub](https://github.com/comfyanonymous/ComfyUI)
- [LM Studio](https://lmstudio.ai)
- [Stable Diffusion](https://github.com/Stability-AI/stablediffusion)

---

**Note**: Pour toute question ou problème, créer une issue sur GitLab.
