import requests
import json

class OllamaClient:
    """
    Local Ollama API Client using standard HTTP requests.
    """
    def __init__(self, base_url="http://localhost:11434"):
        self.base_url = base_url

    def get_models(self):
        """Fetches the list of pulled models in Ollama."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models_data = response.json()
                return [m['name'] for m in models_data.get('models', [])]
            return []
        except Exception:
            return []

    def check_connection(self):
        """Checks if the Ollama server is running and accessible."""
        try:
            response = requests.get(self.base_url, timeout=3)
            return response.status_code == 200
        except Exception:
            return False

    def generate(self, model, prompt, system_prompt=None, options=None):
        """Synchronous completion generate API."""
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False
        }
        if system_prompt:
            payload["system"] = system_prompt
        if options:
            payload["options"] = options
            
        try:
            response = requests.post(url, json=payload, timeout=120)
            if response.status_code == 200:
                return response.json().get("response", "")
            else:
                return f"Error: Ollama returned status code {response.status_code}"
        except Exception as e:
            return f"Ollama connection error: {str(e)}"

    def chat(self, model, messages, stream=False):
        """
        Chat completion API. Supports streaming via generator yield
        or standard synchronous return.
        """
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": model,
            "messages": messages,
            "stream": stream
        }
        
        try:
            if stream:
                response = requests.post(url, json=payload, stream=True, timeout=120)
                if response.status_code == 200:
                    for line in response.iter_lines():
                        if line:
                            data = json.loads(line.decode('utf-8'))
                            yield data.get("message", {}).get("content", "")
                else:
                    yield f"Error: Ollama returned status code {response.status_code}"
            else:
                response = requests.post(url, json=payload, timeout=120)
                if response.status_code == 200:
                    return response.json().get("message", {}).get("content", "")
                else:
                    return f"Error: Ollama returned status code {response.status_code}"
        except Exception as e:
            if stream:
                yield f"Ollama connection error: {str(e)}"
            else:
                return f"Ollama connection error: {str(e)}"
