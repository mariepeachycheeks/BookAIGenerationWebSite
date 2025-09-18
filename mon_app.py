from flask import Flask, render_template, request, redirect, url_for
import json
import os
from datetime import datetime
from lm_studio_client import lm_client 

app = Flask(__name__)

# Fichier pour stocker les réponses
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

"""def save_response(ai_response_text):
    Sauvegarde une nouvelle réponse dans le fichier JSON
    responses = load_responses()
    
    Créer un nouvel objet réponse
    new_response = {
        "id": len(responses) + 1,
        "text": ai_response_text, #promt.text
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    Ajouter à la liste des réponses
    responses.append(new_response)
    
    Sauvegarder dans le fichier JSON
    with open(RESPONSES_FILE, 'w', encoding='utf-8') as f:
        json.dump(responses, f, ensure_ascii=False, indent=4)
    
    return new_response"""

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        prompt = request.form.get('prompt', '').strip()
        if prompt:
            # Sauvegarder la réponse
            saved_demande = save_demandes(prompt)
            # Rediriger vers la page de visualisation avec l'ID de la réponse
            ai_response = lm_client.generate_response(prompt)
            #save_response(ai_response)
            return redirect(url_for('show_demande', demande_id=saved_demande["id"]))
    
    return render_template('index.html')

@app.route('/demande/<int:demande_id>')
def show_demande(demande_id):
    """Affiche une demande et sa réponse"""
    demandes = load_demandes()
    reponses = load_responses()  # Charger aussi les réponses
    
    # Trouver la demande
    demande = next((r for r in demandes if r['id'] == demande_id), None)
    
    # Trouver la réponse correspondante (même ID)
    reponse = next((r for r in reponses if r['id'] == demande_id), None)
    
    if demande:
        return render_template('demande.html', 
                             demande=demande, 
                             reponse=reponse)  # Passer les deux au template
    else:
        return "Demande non trouvée", 404
        
@app.route('/generer_reponses')
def generer_reponses():
    """Route pour générer les réponses AI pour toutes les demandes"""
    result = lm_client.generate_responses_to_new_json('demandes.json', 'responses.json')  
    
    if result['success']:
        return f"Succès: {result['message']}"
    else:
        return f"Erreur: {result.get('error', 'Erreur inconnue')}" 

if __name__ == '__main__':
    app.run(debug=True)