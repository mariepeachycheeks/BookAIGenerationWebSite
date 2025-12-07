import requests
import json
import os
from datetime import datetime
from app.services.vecteurs import StyleVec

systeme_style = StyleVec()
# systeme_style.initial_style_vec() 

DEFAULT_PAGES =10
DEFAULT_AGE=6
LM_MODEL="qwen/qwen3-8b"


class LMStudioClient:
    def __init__(self, base_url="http://127.0.0.1:1234"): 
        self.base_url = base_url
        self.chat_endpoint = f"{base_url}/v1/chat/completions"
    
    def build_messages(self, payload: dict) -> tuple:
        """
        Builds 'system' + 'user' messages for a structured story
        Returns: (messages, detected_style_names)
        """
        lang = payload.get("language", "en").strip()
        age = payload.get("audience_age", None)
        pages = int(payload.get("pages", DEFAULT_PAGES))
        prompt_text = payload.get("prompt", "")


        # style_payload = {"prompt": prompt_text}
        # detected_styles = systeme_style.chercher_style(prompt_text)

        if not systeme_style.style_vec:  # Check if style vectors are initialized
            systeme_style.initial_style_vec()

        style_payload = {"prompt": prompt_text}
        detected_styles = systeme_style.chercher_style(prompt_text)

        # Chemin relatif au fichier
        json_path = os.path.join(os.path.dirname(__file__), 'ListeDesPrompt_final.json')
        with open(json_path, 'r', encoding='utf-8') as f:
            styles_data = json.load(f)


        system_prompt = "You are a storyteller for children and teens"
        style_names = []  # Initialize here to return it later



        if detected_styles and detected_styles[0] not in ["error_http", "error_exception"]:
            style_prompts = []


            for i, style in enumerate(detected_styles[:2]):
                try:
                    style_id = int(style)

                    selected_style = next((item for item in styles_data if item["id"] == style_id), None)
                    if selected_style:
                        style_names.append(selected_style['name'])
                        style_prompts.append(selected_style['system_prompt'])
                        print(f"Style utilisé: {selected_style['name']} (ID: {style_id})")
                except (ValueError, IndexError):
                    continue


            if len(style_prompts) == 2:
                system_prompt = f"You are a storyteller who combines 2 styles'{style_names[0]}' and '{style_names[1]}'. "
                system_prompt += f"{style_prompts[0]} {style_prompts[1]}"
            elif len(style_prompts) == 1:
                system_prompt = style_prompts[0]
        





        constraints = []
        if age:
            constraints.append(f"Target audience: children ~{age} years old.")
        if lang:
            constraints.append(f"Language: write the story in {lang}.")
        if pages:
            constraints.append(f"Length: {pages} pages with 4-5 sentences per page.")
                        
        constraints += [
            "Structure: a global title; a story divided into multiple pages; a distinct optimistic moral at the end.",
            "Ending: the story must end well (happy ending) with a positive moral.",
            "Language: respond strictly in the requested language.",
            "Story quality: create a logical and engaging story with elements of mild suspense or mystery that are age-appropriate.",
            "Suspense: include a little suspicion or mystery that gets resolved positively by the end.",
            # "Safety: content suitable for children; no violence, no inappropriate themes.",
        ]

        constraints_text = "\n".join([f"- {constraint}" for constraint in constraints])

        user_content = (
            f"/no_think"
            f"Write a story for {age}-year-old children in {lang} on the theme: {prompt_text.strip()}\n\n"
            f"REQUIREMENTS:\n{constraints_text}\n\n"
            f"The story should be {pages} pages long, each page with 4-5 short sentences.\n"
            "Format: Separate each page with '---' (three dashes). Include a title at the beginning and a moral at the end.\n"
            "IMPORTANT: The moral MUST be on a separate page, preceded by '---'\n"
            "Example format:\n"
            "Title: [Story Title]\n"
            "---\n"
            "[Text for page 1]\n"
            "---\n"
            "[Text for page 2]\n"
            "---\n"
            "[Text for last page]\n"
            "---\n"
            "Moral: [The moral of the story]\n"
            )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ]

        return messages, style_names

    def generate_response(self, prompt_text, age=None, lang=None, pages=None):

        try:

            story_payload = {
            "prompt": prompt_text,
            "language": lang or "fr",
            "pages": int(pages) if pages else DEFAULT_PAGES,
            "audience_age": int(age) if age else DEFAULT_AGE
        }

            # Construire les messages avec le format structuré et récupérer les styles
            messages, detected_styles = self.build_messages(story_payload)

            # Store detected styles for later use
            self.last_detected_styles = detected_styles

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
                timeout=500 # Timeout plus long pour les histoires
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



