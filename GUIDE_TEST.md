# 🧪 Guide de Test des Nouvelles Routes

## 🚀 Démarrage Rapide

### **Étape 1 : Lancer l'application**
```bash
python run.py
```

L'application démarre sur : **http://127.0.0.1:5000**

---

## 📍 Routes à Tester (dans l'ordre)

### **1️⃣ Route Simple (Existante) - Pour Comparaison**

**URL** : http://127.0.0.1:5000/demande/1

**Ce que vous verrez** :
- Affichage simple de la demande
- Réponse de l'IA en texte brut
- Format basique sans pages

**Capture d'écran attendue** :
```
┌─────────────────────────────────┐
│  Demande #1                     │
│  "googoo gaga"                  │
│                                 │
│  Réponse IA :                   │
│  [Texte complet en une fois]    │
└─────────────────────────────────┘
```

---

### **2️⃣ 🆕 Format Livre Complet**

**URL** : http://127.0.0.1:5000/story/1

**Ce que vous verrez** :
- Titre de l'histoire
- Métadonnées (âge, langue, styles)
- Texte divisé en pages numérotées
- Lecteurs audio (si fichiers générés)
- Bouton "Voir page par page"

**Fonctionnalités** :
- ✅ Affichage de toutes les pages sur une seule vue
- ✅ Numéros de pages
- ✅ Lecteurs audio intégrés
- ✅ CSS du fichier `book.css`

**Capture d'écran attendue** :
```
┌─────────────────────────────────────────┐
│  📖 Histoire #1                         │
│  👶 Âge: ? | 🌍 Langue: fr              │
│  🎨 Styles: [détectés]                  │
│                                         │
│  Page 1                                 │
│  ────────                               │
│  [Texte de la page 1]                  │
│  🔊 [Lecteur audio]                     │
│                                         │
│  [Bouton: Voir page par page]          │
└─────────────────────────────────────────┘
```

---

### **3️⃣ 🆕 Navigation Page par Page (Format Livre Ouvert)**

**URL** : http://127.0.0.1:5000/story/1/page/1

**Ce que vous verrez** :
- Format livre ouvert (2 pages côte à côte)
- Page de gauche + page de droite
- Boutons de navigation ← →
- Audio pour chaque page
- Animation de flip de page (si JavaScript activé)

**Navigation** :
- `/story/1/page/1` → Pages 1 et 2
- `/story/1/page/2` → Pages 2 et 3
- `/story/1/page/3` → Pages 3 et 4
- Etc.

**Capture d'écran attendue** :
```
┌─────────────────────────────────────────────────────┐
│              📖 Histoire #1                         │
│                                                     │
│  ┌──────────────┐      ┌──────────────┐            │
│  │   Page 1     │      │   Page 2     │            │
│  │              │      │              │            │
│  │ [Texte de    │      │ [Texte de    │            │
│  │  la page 1]  │      │  la page 2]  │            │
│  │              │      │              │            │
│  │ 🔊 [Audio]   │      │ 🔊 [Audio]   │            │
│  └──────────────┘      └──────────────┘            │
│                                                     │
│  [← Précédent]          [Suivant →]                │
└─────────────────────────────────────────────────────┘
```

---

### **4️⃣ 🆕 Génération Audio**

**URL** : http://127.0.0.1:5000/story/1/generate-audio

**Ce qui se passe** :
1. Vérifie si TTS est installé
2. Si non : affiche un message d'erreur avec instructions
3. Si oui : génère les fichiers audio et affiche le résultat

**Cas 1 : TTS Non Installé (Votre Cas Actuel)**
```
┌─────────────────────────────────────────┐
│  ❌ TTS non disponible                  │
│                                         │
│  Installez avec:                        │
│  pip install TTS torch pydub            │
└─────────────────────────────────────────┘
```

**Cas 2 : TTS Installé**
```
┌─────────────────────────────────────────┐
│  ✅ 5/5 fichiers audio générés !        │
│                                         │
│  [Lien: Voir l'histoire]                │
└─────────────────────────────────────────┘
```

---

## 🎯 Scénario de Test Complet

### **Test 1 : Comparer Ancien vs Nouveau Format**

1. Ouvrez : http://127.0.0.1:5000/demande/1
   - Observez l'affichage simple

2. Ouvrez : http://127.0.0.1:5000/story/1
   - Comparez avec le nouveau format
   - Vérifiez les métadonnées affichées

---

### **Test 2 : Créer une Histoire avec Pages**

1. Allez sur : http://127.0.0.1:5000/

2. Remplissez le formulaire :
   ```
   Prompt: "Un dragon courageux sauve une princesse"
   Âge: 6
   Langue: Français
   Pages: 5
   ```

3. Soumettez

4. Notez l'ID de la story créée (ex: 37)

5. Testez :
   - http://127.0.0.1:5000/story/37
   - http://127.0.0.1:5000/story/37/page/1

---

### **Test 3 : Navigation Page par Page**

1. Allez sur : http://127.0.0.1:5000/story/1/page/1

2. Cliquez sur "Suivant →"
   → Devrait aller sur `/story/1/page/2`

3. Cliquez sur "← Précédent"
   → Devrait revenir sur `/story/1/page/1`

4. Testez les touches clavier (si JavaScript fonctionne) :
   - Flèche droite (→) : page suivante
   - Flèche gauche (←) : page précédente

---

## 🐛 Problèmes Possibles et Solutions

### **Problème 1 : Page blanche ou erreur 500**

**Cause** : Template manquant ou erreur dans le code

**Solution** :
```bash
# Vérifier les logs
python run.py

# Regarder les erreurs dans le terminal
```

---

### **Problème 2 : "Template not found"**

**Cause** : Templates pas au bon endroit

**Vérification** :
```bash
ls app/templates/stories/
# Devrait afficher : story.html, show_page.html
```

**Solution** :
```bash
# Si manquants, vérifier qu'ils ont été copiés
ls app/templates/stories/
```

---

### **Problème 3 : CSS ne s'applique pas**

**Cause** : book.css manquant

**Vérification** :
```bash
ls app/static/css/
# Devrait afficher : book.css, style.css, login.css
```

**Solution** :
```bash
# Vérifier que book.css existe
cat app/static/css/book.css | head -5
```

---

### **Problème 4 : Audio ne fonctionne pas**

**Cause** : Fichiers audio pas générés ou TTS pas installé

**C'est normal !** Le TTS n'est pas installé par défaut.

**Options** :
1. **Tester sans audio** : Les pages s'affichent quand même
2. **Installer TTS** :
   ```bash
   pip install TTS torch pydub
   ```

---

## 📊 Différences Visuelles Attendues

### **Format Simple (`/demande/1`)**
- Texte brut
- Pas de pagination
- Pas de métadonnées
- Design basique

### **Format Livre (`/story/1`)**
- Pages numérotées
- Métadonnées (âge, langue, styles)
- Lecteurs audio
- Design amélioré avec book.css

### **Navigation Page par Page (`/story/1/page/1`)**
- 2 pages côte à côte
- Boutons de navigation
- Animation de flip
- Audio par page

---

## 🎨 Personnalisation CSS

Si vous voulez modifier l'apparence, éditez :
- `app/static/css/book.css` - Styles format livre
- `app/static/css/style.css` - Styles généraux

---

## 📱 Test sur Mobile

Les routes fonctionnent aussi sur mobile :

1. Trouvez l'IP de votre ordinateur :
   ```bash
   # macOS/Linux
   ifconfig | grep "inet "

   # Windows
   ipconfig
   ```

2. Sur votre téléphone, allez sur :
   ```
   http://[VOTRE_IP]:5000/story/1
   ```

---

## ✅ Checklist de Test

- [ ] Démarrer l'application (`python run.py`)
- [ ] Tester `/demande/1` (format simple)
- [ ] Tester `/story/1` (format livre)
- [ ] Tester `/story/1/page/1` (navigation)
- [ ] Créer une nouvelle story avec nb_pages
- [ ] Tester la nouvelle story
- [ ] Essayer la navigation page par page
- [ ] (Optionnel) Installer TTS et tester l'audio

---

## 🚀 Commande de Démarrage

```bash
cd /Users/yassinefahfouhi/Desktop/L3/fairytailes
python run.py
```

**Puis ouvrez dans votre navigateur** :
- http://127.0.0.1:5000/story/1

---

**Bon test ! 🎉**
