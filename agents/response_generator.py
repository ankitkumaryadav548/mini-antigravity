from agents.ollama_client import OllamaClient

class ResponseGeneratorAgent:
    """
    Synthesizes final answer from planning details, tool execution logs, and memory.
    """
    def __init__(self, client: OllamaClient):
        self.client = client

    def generate_final_response(self, goal, execution_logs, findings, model="tinyllama"):
        """
        Queries Ollama to synthesize a clean, user-friendly final response or report.
        """
        system_prompt = (
            "You are the Response Generator. Your task is to combine the original goal, "
            "the logs of actions taken, and the findings gathered by your tools into a "
            "comprehensive, high-quality response.\n"
            "Format the output beautifully in Markdown. Do not talk about your internal "
            "sub-agents or tool details in the final output unless requested; present the "
            "information directly to the user as their helpful assistant."
        )
        
        prompt = (
            f"User Goal: {goal}\n\n"
            f"Actions Taken:\n{execution_logs}\n\n"
            f"Findings Gathered:\n{findings}\n\n"
            "Final Response (Markdown):"
        )
        
        response = self.client.generate(
            model=model,
            prompt=prompt,
            system_prompt=system_prompt,
            options={"temperature": 0.3}
        )
        return response
