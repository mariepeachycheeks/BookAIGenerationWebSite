# test_models_simple.py
import requests
import json

def test_model(model_name, prompt):
    print(f"\n Test du modèle: {model_name}")
    
    payload = {
        "model": model_name,
        "messages": [
            {
                "role": "system", 
                "content": "Réponds uniquement par 'TEST_OK'"
            },
            {
                "role": "user",
                "content": f"Test: {prompt}"
            }
        ],
        "temperature": 0.1,
        "max_tokens": 10
    }
    
    try:
        response = requests.post(
            "http://127.0.0.1:1234/v1/chat/completions", 
            json=payload,
            timeout=30
        )
        
        print(f" Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()["choices"][0]["message"]["content"]
            print(f" Réponse: {result}")
            return True
        else:
            print(f" Erreur: {response.text}")
            return False
            
    except Exception as e:
        print(f" Exception: {e}")
        return False

# Testez les deux modèles
test_model("qwen/qwen3-8b", "hello")
test_model("qwen/qwen3-8b", "hello")