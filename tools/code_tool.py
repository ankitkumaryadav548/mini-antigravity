from agents.ollama_client import OllamaClient

class CodeTool:
    """
    Generates syntax-highlighted code in Python, C, C++, or Java.
    """
    def __init__(self, client: OllamaClient, model="tinyllama"):
        self.client = client
        self.model = model

    def generate_code(self, language, request):
        """
        Sends code request to local LLM with structural prompts.
        """
        system_prompt = (
            f"You are an expert programmer. Generate clean, comments-heavy, production-ready code in {language}.\n"
            "Respond in two distinct sections:\n"
            "1. CODE: Inside a standard Markdown code block (e.g. ```python ... ```)\n"
            "2. EXPLANATION: A clear, line-by-line explanation of the code design and how to run it."
        )
        
        prompt = (
            f"Programming Language: {language}\n"
            f"Task Request: {request}\n\n"
            "Please output the Code and Explanation:"
        )
        
        response = self.client.generate(
            model=self.model,
            prompt=prompt,
            system_prompt=system_prompt,
            options={"temperature": 0.2}
        )
        return response
