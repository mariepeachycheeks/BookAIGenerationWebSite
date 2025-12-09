import requests

class LMStudioClient:
    def __init__(self, base_url="http://10.42.191.183:1234/v1"):
        self.base_url = base_url
        self.chat_endpoint = f"{base_url}/chat/completions"

    def chat(self, model: str, messages: list, temperature=0.5, max_tokens=500):
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False
        }
        print("data: ", self.chat_endpoint)
        response = requests.post(self.chat_endpoint, json=payload)
        response.raise_for_status()

        data = response.json()
        return data["choices"][0]["message"]["content"]
