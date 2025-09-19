import requests
import json
import os
from datetime import datetime

DEFAULT_PAGES = int(os.getenv("STORY_PAGES", "8"))


class LMStudioClient:
    def __init__(self, base_url="http://127.0.0.1:1234"): 
        self.base_url = base_url
        self.chat_endpoint = f"{base_url}/v1/chat/completions"
    
    def build_messages(self, payload: dict) -> list:
        """
        Construit les messages 'system' + 'user' pour une histoire structurée
        """
        lang = payload.get("language", "fr").strip()
        age = payload.get("audience_age", None)
        style = payload.get("style", None)
        length = payload.get("length", payload.get("lenght", None))
        pages = int(payload.get("pages", DEFAULT_PAGES))
        prompt_text = payload.get("prompt", "")
        
        constraints = []
        if age:
            constraints.append(f"Public cible: enfants ~{age} ans.")
        if style:
            constraints.append(f"Style souhaité: {style}.")
        if length:
            constraints.append(f"Longueur indicative: {length}.")
        
        constraints += [
            "Structure: un titre global; une histoire découpée en plusieurs pages; une morale optimiste distincte à la fin.",
            "Fin: l'histoire doit se terminer bien (happy end) avec une morale positive.",
            "Langue: répondre strictement dans la langue demandée.",
            "Sécurité: contenu adapté à des enfants; pas de violence, pas de thèmes inappropriés.",
        ]

        schema_instruction = f"""
FORMAT DE SORTIE OBLIGATOIRE (JSON UNIQUEMENT, AUCUNE AUTRE SORTIE) :
{{
  "title": "Titre clair et bienveillant",
  "language": "{lang}",
  "age_range": "{str(age) + ' ans' if age else 'enfants'}",
  "pages": [
    {{"page": 1, "text": "2 à 4 phrases courtes pour la page 1."}},
    {{"page": 2, "text": "2 à 4 phrases courtes pour la page 2."}}
    // ... jusqu'à {pages} pages
  ],
  "moral": "Une phrase unique, optimiste et adaptée aux enfants."
}}
RÈGLES DE SORTIE : renvoyer UNIQUEMENT ce JSON, sans markdown, sans code fence, sans commentaire.
Chaque page doit contenir 2 à 4 phrases courtes maximum.
Le récit DOIT se terminer bien, et la morale DOIT être positive et explicite.
"""

        system_content = (
    "Tu es un auteur de littérature jeunesse. "
    "Tu écris des histoires bienveillantes, imagées, adaptées à l'âge indiqué. "
    "TU DOIS IMPÉRATIVEMENT répondre UNIQUEMENT avec un JSON valide, sans aucun texte avant ou après. "
    "NE FAIS PAS de commentaires, NE RÉPÈTE PAS les instructions, GÉNÈRE DIRECTEMENT l'histoire en JSON."
)

        user_content = (
    f"Écris une histoire pour enfants de 8 ans sur: {prompt_text.strip()}\n\n"
    "Format JSON obligatoire:\n"
    "{\n"
    '  "title": "Titre",\n'
    '  "pages": [\n'
    '    {"page": 1, "text": "Texte page 1"},\n'
    '    {"page": 2, "text": "Texte page 2"}\n'
    '  ],\n'
    '  "moral": "Morale positive"\n'
    "}"
)
        return [
            {"role": "system", "content": system_content},
            {"role": "user", "content": user_content},
        ]

    def generate_response(self, prompt_text):
        """
        Envoie une requête à LM Studio avec le format d'histoire structurée
        """
        try:
            # Créer le payload pour l'histoire structurée
            story_payload = {
                "prompt": prompt_text,
                "language": "fr",
                "pages": DEFAULT_PAGES,
                "audience_age": "8"
            }
            
            # Construire les messages avec le format structuré
            messages = self.build_messages(story_payload)
            
            headers = {"Content-Type": "application/json"}
            
            payload = {
                "model": "tinyllama-1.1b-chat-v1.0", 
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 5000  # Augmenté pour les histoires longues
            }
            
            print(f"Envoi de la requête à: {self.chat_endpoint}")
            
            response = requests.post(
                self.chat_endpoint,
                headers=headers,
                json=payload,
                timeout=90  # Timeout plus long pour les histoires
            )
            
            print(f"Réponse HTTP: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content'].strip()
            else:
                print(f"Erreur détaillée: {response.text}")
                return f"Erreur LM Studio: {response.status_code}"
                
        except requests.exceptions.ConnectionError:
            return "Impossible de se connecter à LM Studio. Vérifiez que le serveur est démarré."
        except Exception as e:
            return f"Erreur: {str(e)}"

    def generate_responses_to_new_json(self, input_file='demandes.json', output_file='responses.json'):
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                demandes_data = json.load(f)
            
            all_responses = []

            for item in demandes_data:
                if 'text' in item:
                    prompt = item['text']
                    id = item.get('id', 'N/A')
                    
                    print(f"Traitement du prompt ID {id}: {prompt}")
                    
                    ai_response = self.generate_response(prompt)

                    response_obj = {
                        "id": id,
                        "prompt": prompt,
                        "ai_response": ai_response,
                        "processing_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "original_timestamp": item.get('timestamp', 'N/A')
                    }
                    
                    all_responses.append(response_obj)

            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(all_responses, f, ensure_ascii=False, indent=4)
            
            print(f"Toutes les réponses ont été sauvegardées dans {output_file}")
            return {
                "success": True,
                "message": f"{len(all_responses)} réponses sauvegardées dans {output_file}",
                "output_file": output_file
            }
            
        except FileNotFoundError:
            return {"success": False, "error": f"Fichier {input_file} non trouvé"}
        except json.JSONDecodeError:
            return {"success": False, "error": "Erreur de décodage JSON"}
        except Exception as e:
            return {"success": False, "error": f"Erreur: {str(e)}"}



# Instance globale du client
lm_client = LMStudioClient()


# Exemple d'utilisation
if __name__ == "__main__":
    result = lm_client.generate_responses_to_new_json()
    print(result)