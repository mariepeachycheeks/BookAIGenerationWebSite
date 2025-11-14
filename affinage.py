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
        """
        Builds 'system' + 'user' messages by analyzing keywords in the user prompt
        and associating them with appropriate story styles
        """
        prompt_text = payload.get("prompt", "")

        
        system_content = (
        "You are an API. Your response must be exactly 2 style names from this list separated by a comma.\n"
        "Available styles:\n"
        "- fairytales: magic, princesses, dragons, castles, witches, enchanted worlds\n"
        "- adventure: journeys, quests, exploration, treasure hunts, discoveries, excitement\n" 
        "- fiction: imaginative stories, fantasy worlds, mythical creatures, legends\n"
        "- animals: animal characters, pets, wildlife with human-like qualities\n"
        "- science-fiction: future, space, aliens, robots, technology, time travel\n"
        "- detective: mysteries, puzzles, investigations, clues, secrets, solving cases\n"
        "- nature: environment, forests, seasons, plants, ecological themes, outdoor settings\n"
        "- other: anything that doesn't fit the above categories\n\n"

            "CRITICAL: Your response must contain ONLY the 2 style names, nothing else.\n"
            "No prefixes, no suffixes, no explanations, no thinking, no tags, no examples.\n\n"
            
            "Correct: fairytales,adventure\n"
            "Incorrect: <think>fairytales,adventure</think>\n"
            "Incorrect: I think this is fairytales,adventure\n"
            "Incorrect: The styles are: fairytales,adventure\n\n"
            
            "Order by priority: most relevant first"
            "Your response should look like this exactly: style1,style2"
            "NEVER give your comments, ONLY the choosed styles"
        )
           
        
    
        # user_content = (
        # f"ANALYZE THIS STORY REQUEST:\n"
        # f"User prompt: '{prompt_text}'\n\n"
        # f"Return your analysis in this exact  format:\n"
        # f"{{\n"
        # f'  "detected_styles": ["primary_style", "secondary_style"],\n'
        # f'  "confidence_level": "high/medium/low",\n'
        # f'  "primary_theme": "brief description of main theme",\n'
        # f"}}"
        # )
        user_content = f"Classify this story request: '{prompt_text}'"

        return [
        {"role": "system", "content": system_content},
        {"role": "user", "content": user_content},
        ]

    def build_prompt_filtered(self, payload: dict) -> list:
        """
        Sends the user prompt to LLM for style analysis and returns the detected styles
        """
        # Build the style analysis prompt
        style_messages = self.instruction_style(payload)
        
        # Send to LLM
        try:
            response = requests.post(
            self.chat_endpoint,

            json={
                "model": LM_MODEL,
                "messages": style_messages,
                "temperature": 0.1,
                "max_tokens": 200
            }
        )
        
            if response.status_code == 200:
                llm_response = response.json()["choices"][0]["message"]["content"]
                
            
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
                
        except Exception as e:
            print(f"Error analyzing styles: {e}")
            return ["error_exception"]


lm_filter = LLMFilter()









