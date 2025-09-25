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

def save_response(demande_id, prompt_text, ai_response_text):
   
    responses = load_responses()

    demandes = load_demandes()
    original_timestamp = None

    for demande in demandes:
        if demande['id'] == demande_id:
            original_timestamp = demande['timestamp']
            break
    
    # Créer un nouvel objet réponse
    new_response = {
        "id": demande_id,
        "prompt": prompt_text,
        "ai_response": ai_response_text,
        "processing_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "original_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    # Ajouter à la liste des réponses
    responses.append(new_response)
    
    # Sauvegarder dans le fichier JSON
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
            ai_response = lm_client.generate_response(prompt, age, langue, pages)
            print(ai_response)
            save_response(saved_demande["id"], prompt, ai_response)
            return redirect(url_for('show_demande', demande_id=saved_demande["id"]))
    
    return render_template('index.html')

@app.route('/demande/<int:demande_id>')
def show_demande(demande_id):
    try:
        demandes = load_demandes()  # Retourne [] si fichier vide
        reponses = load_responses()  # Retourne [] si fichier vide
        
        
        #print(f"Demandes: {demandes}")
        #print(f"Reponses: {reponses}")
        
        # Trouver la demande
        demande = None
        if demandes:
            for r in demandes:
                if r['id'] == demande_id:
                    demande = r
                    break
        # Trouver la réponse correspondante
        reponse = None
        if reponses:  # Vérifier si la liste n'est pas vide
            # Essayer différentes clés possibles
            for r in reponses:
                if 'id' in r and r['id'] == demande_id:
                    reponse = r
                    break
            
        
        if demande:
            return render_template('demande.html', 
                                 demande=demande, 
                                 reponse=reponse)
        else:
            return "Demande non trouvée", 404

    except Exception as e: 
            print(f"Erreur dans show_demande: {e}")  
            return "Erreur interne du serveur", 500   
 
        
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