import requests
import json
import re  
import os
from datetime import datetime


LM_MODEL="qwen/qwen3-8b"


class LLMFilter:
    def __init__(self, base_url="http://127.0.0.1:1234"): 
        self.base_url = base_url
        self.chat_endpoint = f"{base_url}/v1/chat/completions"

    def instruction_style(self, payload: dict) -> list:
        prompt_text = payload.get("prompt", "")

        user_content = (
            "CLASSIFICATION TASK: Return exactly 2 numbers from 1-50 separated by comma.\n"
            "FORMAT: number,number\n"
            "NO explanations, NO additional text.\n\n"
            
            "STYLES:\n"
            "1:fairy tale 2:adventure 3:fantasy 4:sci-fi 5:fantastic 6:realistic\n"
            "7:fable 8:mythology 9:animals 10:investigation 11:treasure 12:heroic\n"
            "13:exploration 14:friendship 15:school 16:family 17:love 18:diary\n"
            "19:vacation 20:world tour 21:discovery 22:time travel 23:police\n"
            "24:superpowers 25:magical 26:witchcraft 27:pirates 28:knights\n"
            "29:princess 30:giants 31:elves 32:fairies 33:monsters 34:ghosts\n"
            "35:dreams 36:secret 37:island 38:magic house 39:living toy\n"
            "40:underwater 41:sports 42:music 43:circus 44:farm 45:explorers\n"
            "46:superhero 47:detective 48:inventor 49:ecology 50:cooking \n\n"
            
            "EXAMPLES:\n"
            "panda wants to be pop star:42,9\n"
            "young detective finds missing cookies:10,50\n"
            "toothbrush secret agent:39,10\n"
            "princess finds magical flower:1,29\n\n"
            
            f"{prompt_text}:"
        )
        
        return [{"role": "user", "content": user_content}]
    
        
        # user_content = (
        # f"ANALYZE THIS STORY REQUEST:\n"
        # f"User prompt: '{prompt_text}'\n\n"
        # f"Return your analysis in this exact  format:\n"
        # f"{{\n"
        # f'  "detected_styles": ["primary_style", "secondary_style"],\n'
        # f'  "confidence_level": "high/medium/low",\n'
        # f'  "primary_theme": "brief description of main theme",\n'
        # f"}}"
        # "CRITICAL: Your response must contain ONLY the 2 style names, nothing else.\n"
        # "No prefixes, no suffixes, no explanations, no thinking, no tags, no examples.\n\n"
        
    
     

    def build_prompt_filtered(self, payload: dict) -> list:
        """
        Sends the user prompt to LLM for style analysis and returns the detected styles
        """
  
        style_messages = self.instruction_style(payload)
        
      
        try:
            print(f"Envoi de la requête à {self.chat_endpoint}")  # Debug
            response = requests.post(
            self.chat_endpoint,

            json={
                "model": LM_MODEL,
                "messages": style_messages,
                "temperature": 0.1,  # ← ZÉRO créativité
                "max_tokens": 50,     # ← Seulement assez pour "x,y"
                "stop": [".", "\n", "(", "The", "This"]  # ← Stop aux phrases
            },
            timeout=30
        )
            print(f"Status Code: {response.status_code}")  # Debug
            if response.status_code == 200:
                llm_response = response.json()["choices"][0]["message"]["content"] #distane nomera stiliv z vidpovidi llm v content
                
            
                # Clean the response - remove any extra text
                llm_response = llm_response.strip()
                
                print(f"LLM Raw Response: '{llm_response}'")  # Debug line
                
                # If the LLM returns a comma-separated string, convert to list
                if "," in llm_response:
                    detected_styles = [style.strip() for style in llm_response.split(",")]
                else:
                    # If it's just one style or something else
                    detected_styles = [llm_response]
                
                return detected_styles
            else:
                return ["error_http"]
                
        except requests.exceptions.Timeout:
            print("Timeout lors de l'appel à l'API LLM")
            return ["error_timeout"]
        except requests.exceptions.ConnectionError:
            print("Impossible de se connecter à l'API LLM")
            return ["error_connection"]
        except Exception as e:
            print(f"Erreur inattendue: {e}")
            return ["error_exception"]


lm_filter = LLMFilter()









