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

def save_demandes(prompt_text, age, langue, pages):
    """Sauvegarde une nouvelle demande dans le fichier JSON"""
    demandes = load_demandes()
    
    # Créer un nouvel objet réponse
    new_demande = {
        "id": len(demandes) + 1,
        "text": prompt_text,
        "age": age,
        "langue": langue,
        "pages": pages,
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

def save_response(ai_response_text):
    responses = load_responses()

    new_response = {
        "id": len(responses) + 1,
        "text": ai_response_text,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    responses.append(new_response)
    
    with open(RESPONSES_FILE, 'w', encoding='utf-8') as f:
        json.dump(responses, f, ensure_ascii=False, indent=4)
    
    return new_response

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        age = request.form.get('age', '').strip()
        langue = request.form.get('langue', '').strip()
        pages = request.form.get('pages', '').strip()
        prompt = request.form.get('prompt', '').strip()
        if prompt and age and langue and pages:
            # Sauvegarder la réponse
            saved_demande = save_demandes(prompt, age, langue, pages)
            # Rediriger vers la page de visualisation avec l'ID de la réponse
            ai_response = lm_client.generate_response(prompt)
            print(ai_response)
            save_response(ai_response)
            return redirect(url_for('show_demande'))
    
    return render_template('index.html')

@app.route('/demande')
def show_demande():
    reponses = load_responses()  
    demandes = load_demandes()  
    reponse = reponses[-1]
    demande = demandes[-1]
    
   
    return render_template('demande.html', reponse=reponse, demande = demande)  
 
        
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