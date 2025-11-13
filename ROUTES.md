# 📍 Guide des Routes

Ce document liste toutes les routes disponibles dans l'application FairyTales.

---

## 🏠 Routes Principales

### **GET /** - Page d'accueil
- **Fichier** : `app/routes/main.py:9`
- **Template** : `app/templates/index.html`
- **Description** : Formulaire de création d'histoires
- **Paramètres de formulaire (POST)** :
  - `prompt` (requis) : Texte de la demande
  - `age` (optionnel) : Âge cible
  - `language` (optionnel) : Langue (fr/en/es)
  - `nb_pages` (optionnel) : Nombre de pages

**Exemple** :
```
http://127.0.0.1:5000/
```

---

## 🔐 Routes d'Authentification

### **GET/POST /login** - Connexion
- **Fichier** : `app/routes/auth.py`
- **Template** : `app/templates/auth/login.html`
- **Description** : Page de connexion

---

## 📖 Routes Stories

### **1. GET /demande/<int:demande_id>** - Afficher une demande
- **Fichier** : `app/routes/stories.py:10`
- **Template** : `app/templates/stories/demande.html`
- **Description** : Affiche une demande et sa réponse (format simple)

**Exemple** :
```
http://127.0.0.1:5000/demande/1
```

---

### **2. GET /stories** - Liste des histoires
- **Fichier** : `app/routes/stories.py:32`
- **Template** : `app/templates/stories/list.html`
- **Description** : Liste toutes les histoires créées

**Exemple** :
```
http://127.0.0.1:5000/stories
```

---

### **3. GET /story/<int:story_id>** - Afficher une histoire (format livre)
- **Fichier** : `app/routes/stories.py:59`
- **Template** : `app/templates/stories/story.html`
- **Description** : Affiche une histoire complète divisée en pages avec audio optionnel

**Fonctionnalités** :
- ✅ Division automatique en pages
- ✅ Support audio (si fichiers générés)
- ✅ Affichage des métadonnées (âge, langue, styles)

**Exemple** :
```
http://127.0.0.1:5000/story/1
```

**Utilise** :
- `story.nb_pages` pour diviser le texte
- Fichiers audio dans `app/static/output_audio/story_{id}/`

---

### **4. GET /story/<int:story_id>/page/<int:page_num>** - Navigation page par page
- **Fichier** : `app/routes/stories.py:113`
- **Template** : `app/templates/stories/show_page.html`
- **Description** : Affiche 2 pages côte à côte (format livre ouvert)

**Fonctionnalités** :
- ✅ Navigation page par page
- ✅ Format livre (2 pages simultanées)
- ✅ Audio par page
- ✅ Boutons précédent/suivant

**Exemple** :
```
http://127.0.0.1:5000/story/1/page/1
http://127.0.0.1:5000/story/1/page/2
```

**Navigation** :
- Page 1 : affiche pages 1 et 2
- Page 2 : affiche pages 2 et 3
- Etc.

---

### **5. GET /story/<int:story_id>/generate-audio** - Générer l'audio
- **Fichier** : `app/routes/stories.py:172`
- **Description** : Génère les fichiers audio pour toutes les pages
- **Nécessite** : TTS installé (`pip install TTS torch pydub`)

**Fonctionnalités** :
- ✅ Génération audio pour chaque page
- ✅ Utilise la langue de l'histoire
- ✅ Stocke dans `app/static/output_audio/story_{id}/`

**Exemple** :
```
http://127.0.0.1:5000/story/1/generate-audio
```

**Résultat** :
```
✅ 5/5 fichiers audio générés !
Fichiers créés:
- app/static/output_audio/story_1/page_1.wav
- app/static/output_audio/story_1/page_2.wav
- app/static/output_audio/story_1/page_3.wav
- ...
```

---

### **6. GET /generer_reponses** - Générer les réponses manquantes
- **Fichier** : `app/routes/stories.py:38`
- **Description** : Génère les réponses IA pour les stories qui n'en ont pas

**Exemple** :
```
http://127.0.0.1:5000/generer_reponses
```

---

## 🔄 Flux Complet d'Utilisation

### **Scénario 1 : Créer et Lire une Histoire Simple**

```
1. Aller sur /
2. Remplir le formulaire
3. Soumettre
4. → Redirigé vers /demande/{id}
5. Lire l'histoire
```

---

### **Scénario 2 : Créer une Histoire avec Pages + Audio**

```
1. Aller sur /
2. Remplir:
   - Prompt: "Histoire de dragon"
   - Âge: 5
   - Langue: Français
   - Pages: 5
3. Soumettre
4. → Story créée avec id=10

5. Aller sur /story/10/generate-audio
   → Génère 5 fichiers audio

6. Aller sur /story/10
   → Affiche l'histoire avec lecture audio

7. OU aller sur /story/10/page/1
   → Format livre avec navigation
```

---

## 📊 Comparaison des Formats d'Affichage

| Route | Format | Audio | Navigation | Usage |
|-------|--------|-------|------------|-------|
| `/demande/{id}` | Simple | ❌ | ❌ | Vue rapide |
| `/story/{id}` | Pages complètes | ✅ | ❌ | Lecture complète |
| `/story/{id}/page/{n}` | Livre ouvert | ✅ | ✅ | Lecture interactive |

---

## 🎨 Templates Utilisés

```
app/templates/
├── index.html                    # Formulaire de création
├── auth/
│   └── login.html               # Connexion
└── stories/
    ├── demande.html             # Vue simple d'une story
    ├── list.html                # Liste des stories
    ├── story.html               # Histoire complète avec pages
    └── show_page.html           # Navigation page par page
```

---

## 🔧 Assets Statiques

```
app/static/
├── css/
│   ├── style.css                # Styles principaux
│   ├── login.css                # Styles login
│   └── book.css                 # Styles format livre
├── js/
│   └── story.js                 # Interactivité livre
└── output_audio/
    └── story_{id}/
        ├── page_1.wav
        ├── page_2.wav
        └── ...
```

---

## 🧪 Tester les Routes

### **Test 1 : Page d'accueil**
```bash
curl http://127.0.0.1:5000/
```

### **Test 2 : Créer une story**
```bash
curl -X POST http://127.0.0.1:5000/ \
  -d "prompt=Test&age=5&language=fr&nb_pages=3"
```

### **Test 3 : Voir une story**
```bash
curl http://127.0.0.1:5000/story/1
```

### **Test 4 : Générer audio**
```bash
curl http://127.0.0.1:5000/story/1/generate-audio
```

---

## ⚙️ Configuration

### **Variables Utilisées**

```python
# Dans Story model
story.nb_pages        # Nombre de pages à générer
story.language        # Langue pour l'audio
story.ai_response     # Texte à diviser en pages

# Dans les routes
PARAGRAPHS = story.ai_response.split('\n\n')
ITEMS_PER_PAGE = len(PARAGRAPHS) // story.nb_pages
```

---

## 🐛 Dépannage

### **404 Not Found**
```
Vérifier que la story existe:
python -c "from app.models import Story; from app import create_app; app = create_app(); app.app_context().push(); print(Story.query.get(1))"
```

### **Audio ne se génère pas**
```
1. Vérifier TTS installé:
   python -c "from app.services import tts_service; print(tts_service.TTS_AVAILABLE)"

2. Installer si nécessaire:
   pip install TTS torch pydub
```

### **Pages vides**
```
Vérifier que ai_response n'est pas vide:
python view_db.py stories 1
```

---

## 📚 Ressources

- **Documentation Flask** : https://flask.palletsprojects.com/
- **Templates Jinja2** : https://jinja.palletsprojects.com/
- **Coqui TTS** : https://github.com/coqui-ai/TTS

---

**Dernière mise à jour** : 24 octobre 2025
**Version** : 2.0 (avec routes mariia_version intégrées)
