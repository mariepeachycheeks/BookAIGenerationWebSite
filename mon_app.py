from flask import Flask, render_template, request, redirect, url_for
import json
import os
from datetime import datetime

app = Flask(__name__)

# Fichier pour stocker les réponses
RESPONSES_FILE = 'responses.json'

def load_responses():
    """Charge les réponses depuis le fichier JSON"""
    if os.path.exists(RESPONSES_FILE):
        with open(RESPONSES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_response(prompt_text):
    """Sauvegarde une nouvelle réponse dans le fichier JSON"""
    responses = load_responses()
    
    # Créer un nouvel objet réponse
    new_response = {
        "id": len(responses) + 1,
        "text": prompt_text,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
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
        prompt = request.form.get('prompt', '').strip()
        if prompt:
            # Sauvegarder la réponse
            saved_response = save_response(prompt)
            # Rediriger vers la page de visualisation avec l'ID de la réponse
            return redirect(url_for('show_response', response_id=saved_response["id"]))
    
    return render_template('index.html')

@app.route('/response/<int:response_id>')
def show_response(response_id):
    """Affiche une réponse spécifique"""
    responses = load_responses()
    
    # Trouver la réponse avec l'ID correspondant
    response = next((r for r in responses if r['id'] == response_id), None)
    
    if response:
        return render_template('response.html', response=response)
    else:
        return "Réponse non trouvée", 404

if __name__ == '__main__':
    app.run(debug=True)