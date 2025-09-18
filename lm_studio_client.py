import requests
import json
from datetime import datetime

class LMStudioClient:
    def __init__(self, base_url="http://127.0.0.1:1234"): 
        self.base_url = base_url
        self.chat_endpoint = f"{base_url}/v1/chat/completions"  # Cette ligne de code construit l'URL complète pour l'endpoint de l'API de LM Studio.
       
    
    def generate_responses_to_new_json(self, input_file='demandes.json', output_file='responses.json'):
        try:
            
            with open(input_file, 'r', encoding='utf-8') as f:
                demandes_data = json.load(f)
            
            all_responses = []
        
            for item in demandes_data:
                if 'text' in item:  # Utilise 'text' car c'est le champ dans votre JSON
                    prompt = item['text']
                    original_id = item.get('id', 'N/A')
                    
                    print(f"Traitement du prompt ID {original_id}: {prompt}")
                    
                    
                    ai_response = self.generate_response(prompt)

                    # Créer l'objet réponse complet
                    response_obj = {
                        "original_id": original_id,
                        "prompt": prompt,
                        "ai_response": ai_response,
                       # "processing_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), shob jnati coli ai vidpoviv
                        #"original_timestamp": item.get('timestamp', 'N/A') shob znati koli buv zapros
                    }
                    
                    # Ajouter le résultat à la liste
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
    



    
    def generate_response(self, prompt):
        """Envoie une requête à LM Studio et retourne la réponse"""
        try:
            headers = {
                "Content-Type": "application/json"
            }
            
            
            payload = {
                "model": "TheBloke/TinyLlama-1.1B-Chat-v1.0-GGUF", 
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 500
            }
            
            # ENSUITE afficher les messages de debug
            print(f"Tentative de connexion à: {self.chat_endpoint}")
           
            
           
            response = requests.post(
                self.chat_endpoint,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            
            print(f"Réponse HTTP: {response.status_code}")
            print(f"Contenu de la réponse: {response.text}")
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content'].strip()
            else:
                
                print("Tentative avec l'endpoint alternatif...")
                self.chat_endpoint = f"{self.base_url}/v1/chst/completions"
                response = requests.post(
                    self.chat_endpoint,
                    headers=headers,
                    json=payload,
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result['choices'][0]['message']['content'].strip()
                else:
                    return f"Erreur LM Studio: {response.status_code} - {response.text}"
                
        except requests.exceptions.ConnectionError:
            return "Impossible de se connecter à LM Studio. Vérifiez que le serveur est démarré."
        except Exception as e:
            return f"Erreur: {str(e)}"

# Instance globale du client
lm_client = LMStudioClient()