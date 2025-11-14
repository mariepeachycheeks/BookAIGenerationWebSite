import requests
import json
import os
from datetime import datetime

DEFAULT_PAGES =10
DEFAULT_AGE=10
LM_MODEL="qwen/qwen3-8b"


class LMStudioClient:
    def __init__(self, base_url="http://127.0.0.1:1234"): 
        self.base_url = base_url
        self.chat_endpoint = f"{base_url}/v1/chat/completions"
    
    def build_messages(self, payload: dict) -> list:
        """
        Builds 'system' + 'user' messages for a structured story
        """
        lang = payload.get("language", "en").strip()
        age = payload.get("audience_age", None)
        style = payload.get("style", None)
        length = payload.get("length", payload.get("lenght", None))
        pages = int(payload.get("pages", DEFAULT_PAGES))
        prompt_text = payload.get("prompt", "")
        
        constraints = []
        if age:
            constraints.append(f"Target audience: children ~{age} years old.")
        if style:
            constraints.append(f"Desired style: {style}.")
        if length:
            constraints.append(f"Indicative length: {length}.")
        
        constraints += [
            "Structure: a global title; a story divided into multiple pages; a distinct optimistic moral at the end.",
            "Ending: the story must end well (happy ending) with a positive moral.",
            "Language: respond strictly in the requested language.",
            "Safety: content suitable for children; no violence, no inappropriate themes.",
        ]

        schema_instruction = f"""
    GENERATE A COMPLETE STORY FOR {age}-YEAR-OLD CHILDREN IN {lang}.

    THEME: {prompt_text.strip()}

    INSPIRATION:
    - Style of classic fairy tales by Charles Perrault
    - Atmosphere of the Brothers Grimm (child-adapted version)
    - Magic of old Disney movies
    - Traditional narrative structure of fairy tales

    OUTPUT FORMAT:
    - A CAPTIVATING TITLE
    - {pages} PAGES WITH 4-5 SHORT SENTENCES PER PAGE
    - A POSITIVE MORAL AT THE END

    EXAMPLE FORMAT:

    TITLE: The Adventure of the Little Pirate

    PAGE 1: Lily was a brave young girl who dreamed of sailing the seas.
    PAGE 2: She built her own boat with old sheets and a wooden crate.
    PAGE 3: With her faithful parrot, she set out to find a hidden treasure.
    PAGE 4: After many adventures, she discovered that true treasure was friendship.
    .
    .
    .
    PAGE {pages}: End
    MORAL: The greatest riches are those we share with our friends.

    GENERATE THE STORY DIRECTLY IN THIS FORMAT, JUST THE TEXT, NO COMMENTS, NO REFLECTIONS.
    """

        system_content = (
        "You are a wonderful storyteller for children, inspired by the great masters of fairy tales. "
        "Your style is inspired by Charles Perrault, the Brothers Grimm, and the magic of old Disney movies. "
        "You write magical, touching stories adapted to children's age. "
        "Use simple language, short sentences, and positive morals. "
        "Tell a complete story with a beginning, middle, and happy ending. "
        "Include classic fairy tale elements: archetypal characters, challenges to overcome, subtle magic. "
        "Do not comment on the format, generate the story directly."
    )

        user_content = (
        f"Write a story for {age}-year-old children in {lang} on the theme: {prompt_text.strip()}\n\n"
        f"Style: classic fairy tale like Charles Perrault or the Brothers Grimm\n"
        f"The story should be {pages} pages long, each page with 4-5 short sentences.\n"
        "Natural format like a real children's book, with a title, numbered pages, and a moral.\n"
        "Draw inspiration from the magic of old Disney movies to create an enchanted atmosphere."
    )
        
        return [
            {"role": "system", "content": system_content},
            {"role": "user", "content": user_content},
        ]

    def generate_response(self, prompt_text, age=None, lang=None, pages=None):
        
        try:
            # Créer le payload pour l'histoire structurée
            story_payload = {
            "prompt": prompt_text,
            "language": lang or "fr", 
            "pages": int(pages) if pages else DEFAULT_PAGES, 
            "audience_age": int(age) if pages else DEFAULT_AGE
        }
            
            # Construire les messages avec le format structuré
            messages = self.build_messages(story_payload)
            
            headers = {"Content-Type": "application/json"}
            
            payload = {
                "model": LM_MODEL, 
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 5000  # Augmenté pour les histoires longues
            }
            
            print(f"Envoi de la requête à: {self.chat_endpoint}")
            
            response = requests.post(
                self.chat_endpoint,
                headers=headers,
                json=payload,
                timeout=150 # Timeout plus long pour les histoires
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


# Instance globale du client
lm_client = LMStudioClient()
























    # def generate_responses_to_new_json(self, input_file='demandes.json', output_file='responses.json'):
    #     try:
    #         with open(input_file, 'r', encoding='utf-8') as f:
    #             demandes_data = json.load(f)
            
    #         all_responses = []

    #         for item in demandes_data:
    #             if 'text' in item:
    #                 prompt = item['text']
    #                 id = item.get('id', 'N/A')
                    
    #                 print(f"Traitement du prompt ID {id}: {prompt}")
                    
    #                 ai_response = self.generate_response(prompt, age, lang, pages)

    #                 response_obj = {
    #                     "id": id,
    #                     "age": age,
    #                     "language": lang,
    #                     "nb_pages": pages,
    #                     "prompt": prompt,
    #                     "ai_response": ai_response,
    #                     "processing_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    #                     "original_timestamp": item.get('timestamp', 'N/A')
    #                 }
                    
    #                 all_responses.append(response_obj)

    #         with open(output_file, 'w', encoding='utf-8') as f:
    #             json.dump(all_responses, f, ensure_ascii=False, indent=4)
            
    #         print(f"Toutes les réponses ont été sauvegardées dans {output_file}")
    #         return {
    #             "success": True,
    #             "message": f"{len(all_responses)} réponses sauvegardées dans {output_file}",
    #             "output_file": output_file
    #         }
            
    #     except FileNotFoundError:
    #         return {"success": False, "error": f"Fichier {input_file} non trouvé"}
    #     except json.JSONDecodeError:
    #         return {"success": False, "error": "Erreur de décodage JSON"}
    #     except Exception as e:
    #         return {"success": False, "error": f"Erreur: {str(e)}"}



