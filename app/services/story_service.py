import json
import os
from datetime import datetime

DEMANDES_FILE = 'demandes.json'
RESPONSES_FILE = 'responses.json'

def load_demandes():
    """Charge les demandes depuis le fichier JSON"""
    if os.path.exists(DEMANDES_FILE):
        with open(DEMANDES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_demandes(prompt_text):
    """Sauvegarde une nouvelle demande dans le fichier JSON"""
    demandes = load_demandes()

    # Créer un nouvel objet réponse
    new_demande = {
        "id": len(demandes) + 1,
        "text": prompt_text,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    # Ajouter à la liste des réponses
    demandes.append(new_demande)

    # Sauvegarder dans le fichier JSON
    with open(DEMANDES_FILE, 'w', encoding='utf-8') as f:
        json.dump(demandes, f, ensure_ascii=False, indent=4)

    return new_demande


def load_responses():


    if os.path.exists(RESPONSES_FILE):
        with open(RESPONSES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []
