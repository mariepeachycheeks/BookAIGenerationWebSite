from flask import Flask, render_template, request, redirect, url_for
import json
import os
from datetime import datetime
from lm_studio_client import lm_client
from affinage import lm_filter  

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

def save_demandes(prompt_text, age, lang, pages):
    """Sauvegarde une nouvelle demande dans le fichier JSON"""
    demandes = load_demandes()
    
    # Créer un nouvel objet réponse
    new_demande = {
        "id": len(demandes) + 1,
        "age": age,
        "language": lang,
        "nb_pages": pages,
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


def save_response(demande_id, ai_response_text):
   
    responses = load_responses()

    demandes = load_demandes()
    original_timestamp = None


       
    for demande in demandes:
        if demande['id'] == demande_id:
            original_timestamp = demande['timestamp']
            age=demande['age']
            nb_pages=demande['nb_pages']
            language=demande['language']
            prompt=demande['text']
            break
    
                    
    # Créer un nouvel objet réponse
    new_response = {
        "id": demande_id,
        "age": age,
        "language": language,
        "nb_pages": nb_pages,
        "demande": prompt,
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
        age = request.form.get('age', '').strip()
        lang = request.form.get('langue', '').strip()  # Note: 'langue' vient du formulaire
        pages = request.form.get('pages', '').strip()
        
        if prompt and age and lang and pages:
            

            style_payload = {"prompt": prompt}
            detected_styles = lm_filter.build_prompt_filtered(style_payload)

            saved_demande = save_demandes(prompt, age, lang, pages)
            
            # Générer la réponse avec tous les paramètres
            ai_response = lm_client.generate_response(prompt, age, lang, pages)

            #ai_response = f"STYLES DETECTED: {', '.join(detected_styles)}"
            
            # Sauvegarder la réponse
            save_response(saved_demande["id"], ai_response)
            
            return redirect(url_for('show_demande', demande_id=saved_demande["id"]))
        
        # Si des champs sont manquants, on reste sur la page avec les valeurs
        return render_template('index.html', 
                             age=age, 
                             lang=lang, 
                             pages=pages, 
                             prompt=prompt)
    
    # GET request - afficher le formulaire vide
    return render_template('index.html')

# @app.route('/test_style_analysis')
# def test_style_analysis():
#     """Test route to check if style analysis works"""
#     test_payload = {
#         "prompt": "tell me a story about a girl pirate who's is the best friend is the rabbit"
#     }
    
#     try:
#         # Test your style analysis
#         detected_styles = lm_filter.build_prompt_filtered(test_payload)
        
#         return f"""
#         <h1>Style Analysis Test</h1>
#         <p>Prompt: {test_payload['prompt']}</p>
#         <p>Detected Styles: {detected_styles}</p>
#         <p><a href="/">Back to Home</a></p>
#         """
#     except Exception as e:
#         return f"Error: {e}"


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
      
    

if __name__ == '__main__':
    app.run(debug=True)



















        
# @app.route('/generer_reponses')
# def generer_reponses():
#     """Route pour générer les réponses AI pour toutes les demandes"""
#     result = lm_client.generate_responses_to_new_json('demandes.json', 'responses.json')  
    
#     if result['success']:
#         return f"Succès: {result['message']}"
#     else:
#         return f"Erreur: {result.get('error', 'Erreur inconnue')}" 
