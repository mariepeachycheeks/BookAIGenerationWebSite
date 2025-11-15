# 🎨 Intégration du système de Nadia

## ✅ Fichiers intégrés

Les fichiers suivants ont été récupérés depuis la branche `Nadia's_version` et intégrés dans `app/services/` :

### 1. **vecteurs.py** - Système de vectorisation de styles
- **Rôle** : Utilise des embeddings sémantiques pour détecter les styles d'histoires
- **Technologie** : `sentence-transformers` avec le modèle `all-MiniLM-L6-v2`
- **Fonctionnement** : Compare le prompt utilisateur avec 50 descriptions de styles prédéfinies

### 2. **style_descrip.py** - Descriptions des 50 styles
- **Contenu** : Dictionnaire `STYLES_WITH_DESCRIPTIONS` avec 50 styles détaillés
- **Exemples** : fairy tale, adventure, fantasy, sci-fi, detective, pirates, etc.
- **Format** : Chaque style a un ID (1-50) et une description riche en mots-clés

### 3. **affinage.py** - Filtre LLM pour styles
- **Rôle** : Utilise LM Studio pour classifier les prompts en 2 styles dominants
- **Méthode** : Envoie un prompt structuré au LLM qui retourne `style1,style2`
- **Fallback** : Si le système vectoriel échoue

### 4. **lm_studio_client.py** - Client LM Studio enrichi
- **Nouvelle fonctionnalité** : Génération d'histoires avec prompts système personnalisés selon le style
- **Méthode** : `build_messages()` construit des messages système/user optimisés par style
- **Format** : Retourne une histoire structurée en JSON avec pages

### 5. **ListeDesPrompt_final.json** - Prompts système par style
- **Contenu** : 50 prompts système (un par style)
- **Usage** : Chaque prompt guide le LLM pour générer une histoire dans un style spécifique
- **Exemples** : "You are a narrator specialized in fairy tales...", "You are a narrator specialized in adventure stories..."

---

## 🔄 Flux de génération d'histoire

Voici comment fonctionne maintenant la génération d'une histoire :

```
1. Utilisateur entre un prompt : "Raconte une histoire sur un dragon magique"
         ↓
2. Route /app/routes/main.py récupère :
   - prompt : "Raconte une histoire sur un dragon magique"
   - age : "8"
   - language : "fr"
   - pages : "10"
         ↓
3. Construction du payload :
   {
     "prompt": "Raconte une histoire sur un dragon magique",
     "audience_age": 8,
     "language": "fr",
     "pages": 10
   }
         ↓
4. lm_client.generate_response_with_payload(payload)
         ↓
5. Système de détection de styles (Nadia) :
   a) StyleVec.chercher_style(prompt) - Embeddings sémantiques
      → Compare le prompt avec les 50 descriptions de styles
      → Retourne les 2 IDs les plus similaires : [1, 2] (fairy tale, adventure)

   b) Si échec, affinage.lm_filter() utilise LM Studio pour classifier
         ↓
6. Récupération des prompts système :
   - Style ID 1 → "You are a narrator specialized in classic fairy tales..."
   - Style ID 2 → "You are a narrator specialized in adventure stories..."
         ↓
7. Construction des messages pour LM Studio :
   [
     {
       "role": "system",
       "content": "You are a storyteller... Focus on fairy tales and adventure... Age: 8, Language: fr, Pages: 10"
     },
     {
       "role": "user",
       "content": "Raconte une histoire sur un dragon magique"
     }
   ]
         ↓
8. Envoi à LM Studio (qwen/qwen3-8b)
         ↓
9. Réception de l'histoire générée
         ↓
10. Sauvegarde dans la DB :
    Story(
      text="Raconte une histoire sur un dragon magique",
      ai_response="Il était une fois un dragon...",
      age="8",
      language="fr",
      nb_pages=10
    )
         ↓
11. Redirection vers /demande/<id> pour afficher l'histoire
```

---

## 📊 Avantages du système de Nadia

### 1. **Détection automatique de styles**
- Pas besoin que l'utilisateur choisisse le style
- Le système détecte automatiquement le style du prompt
- Combine 2 styles pour des histoires plus riches

### 2. **Prompts système optimisés**
- Chaque style a son propre prompt système expert
- Guide le LLM pour générer des histoires cohérentes avec le style
- Exemples de références pour chaque style (ex: "Cinderella" pour fairy tales)

### 3. **Double système de détection**
- **Primaire** : Vectorisation sémantique (rapide, précis)
- **Fallback** : Classification LLM (si vecteurs non initialisés)

### 4. **Personnalisation avancée**
- Âge de l'audience
- Langue (fr, en, es...)
- Nombre de pages
- Styles détectés automatiquement

---

## 🚀 Utilisation

### Installation des dépendances

```bash
pip install -r requirements.txt
```

**Nouvelles dépendances ajoutées** :
- `numpy==1.24.3` - Calculs vectoriels
- `scikit-learn==1.3.0` - Similarité cosinus
- `sentence-transformers==2.2.2` - Embeddings sémantiques

### Lancer l'application

```bash
python3 run.py
```

### Générer une histoire

1. Aller sur http://127.0.0.1:5000/
2. Remplir le formulaire :
   - **Prompt** : "Raconte une histoire sur un robot explorateur dans l'espace"
   - **Âge** : 10
   - **Langue** : fr
   - **Pages** : 5
3. Cliquer sur "Générer"
4. Le système :
   - Détecte automatiquement les styles (probablement "sci-fi" + "adventure")
   - Génère une histoire avec un prompt système optimisé
   - Sauvegarde dans la base de données
   - Affiche l'histoire

---

## 🔧 Configuration

### Modifier les styles disponibles

Éditer `app/services/style_descrip.py` :

```python
STYLES_WITH_DESCRIPTIONS = {
    1: "fairy tale - enchanted castles, magical transformations...",
    2: "adventure - perilous quests, hidden treasures...",
    # Ajouter vos propres styles ici
    51: "custom_style - description with keywords..."
}
```

### Modifier les prompts système

Éditer `app/services/ListeDesPrompt_final.json` :

```json
[
  {
    "id": 1,
    "name": "Fairy Tale",
    "system_prompt": "You are a narrator specialized in..."
  }
]
```

### Désactiver la détection de styles

Si vous voulez revenir à la version simple sans détection de styles, modifier `app/routes/main.py` :

```python
# Au lieu de :
ai_response = lm_client.generate_response_with_payload(payload)

# Utiliser :
ai_response = lm_client.generate_response(prompt)
```

---

## 🧪 Test du système

### Test 1 : Fairy tale

```
Prompt : "Une princesse trouve une fleur magique dans la forêt"
Styles détectés : [1 (fairy tale), 29 (princess)]
Résultat attendu : Histoire de conte de fées avec princesse
```

### Test 2 : Science-fiction

```
Prompt : "Un robot découvre une planète habitée par des aliens"
Styles détectés : [4 (sci-fi), 13 (exploration)]
Résultat attendu : Histoire de science-fiction avec exploration spatiale
```

### Test 3 : Detective

```
Prompt : "Un chat détective résout le mystère des cookies disparus"
Styles détectés : [10 (investigation), 9 (animals)]
Résultat attendu : Histoire d'enquête avec personnages animaux
```

---

## 📝 Structure des fichiers

```
app/services/
├── vecteurs.py                    # Système de vectorisation
├── style_descrip.py               # 50 descriptions de styles
├── affinage.py                    # Filtre LLM alternatif
├── lm_studio_client.py            # Client enrichi
└── ListeDesPrompt_final.json      # Prompts système par style
```

---

## ⚠️ Notes importantes

### 1. **Premier lancement lent**
Le premier appel à `chercher_style()` est lent car il initialise les vecteurs pour les 50 styles. Les appels suivants sont rapides car les vecteurs sont mis en cache.

### 2. **Modèle sentence-transformers**
Le modèle `all-MiniLM-L6-v2` sera téléchargé automatiquement au premier lancement (environ 90 MB).

### 3. **Compatibilité Apple Silicon**
Le code force l'utilisation du CPU pour éviter les problèmes de mémoire GPU sur Apple Silicon :
```python
os.environ['PYTORCH_MPS_DISABLE'] = '1'
```

### 4. **LM Studio requis**
Le système nécessite que LM Studio soit lancé sur le port 1234 avec le modèle `qwen/qwen3-8b`.

---

## 🎉 Résumé

Vous pouvez maintenant :
- ✅ Générer des histoires avec détection automatique de styles
- ✅ Utiliser 50 styles prédéfinis
- ✅ Personnaliser par âge, langue et nombre de pages
- ✅ Sauvegarder automatiquement dans la base de données
- ✅ Profiter de prompts système optimisés par style

**Auteur du système de détection** : Nadia
**Intégration** : Claude Code
**Date** : 14 novembre 2025
