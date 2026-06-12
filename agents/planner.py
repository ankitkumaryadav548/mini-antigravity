import json
import re
from agents.ollama_client import OllamaClient

class PlannerAgent:
    """
    Decomposes user goals into structured sub-tasks.
    """
    def __init__(self, client: OllamaClient):
        self.client = client

    def create_plan(self, goal, model="tinyllama"):
        """
        Queries the Ollama model to generate a plan.
        Falls back to rule-based template if LLM output fails to parse.
        """
        system_prompt = (
            "You are the Task Planner. Break down the user's goal into a list of logical steps/tasks.\n"
            "Respond ONLY with a JSON array of strings containing the sub-tasks.\n"
            "Do not include any chat formatting, greetings, markdown blocks (other than json blocks), or extra text.\n"
            "Example output:\n"
            "[\n"
            "  \"Search the web for SpaceX Starship launch details\",\n"
            "  \"Read and summarize the latest updates\",\n"
            "  \"Generate a detailed research report\"\n"
            "]"
        )
        
        prompt = f"Goal: {goal}\n\nTasks JSON:"
        
        raw_response = self.client.generate(
            model=model,
            prompt=prompt,
            system_prompt=system_prompt,
            options={"temperature": 0.1}
        )
        
        # Clean up output formatting (remove markdown blocks if present)
        cleaned = raw_response.strip()
        if cleaned.startswith("```"):
            # Strip markdown json block wrappers
            cleaned = re.sub(r"^```[a-zA-Z]*\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned)
            cleaned = cleaned.strip()

        # Try to find JSON array using regex if other text is included
        array_match = re.search(r"\[\s*\".*\"\s*\]", cleaned, re.DOTALL)
        if array_match:
            cleaned = array_match.group(0)
            
        try:
            plan = json.loads(cleaned)
            if isinstance(plan, list) and len(plan) > 0:
                return plan
        except Exception:
            pass
            
        # If parsing fails or output is invalid, fallback to heuristic rules
        return self._generate_fallback_plan(goal)

    def _generate_fallback_plan(self, goal):
        """
        Heuristic fallback planner if the tiny model fails to yield valid JSON.
        """
        goal_lower = goal.lower()
        if "code" in goal_lower or "program" in goal_lower or "script" in goal_lower or "write a" in goal_lower:
            return [
                "Decompose project structure and dependencies",
                f"Write source code for: {goal}",
                "Review code safety and logic",
                "Explain the generated files and implementation details"
            ]
        elif "search" in goal_lower or "research" in goal_lower or "find" in goal_lower or "latest" in goal_lower or "news" in goal_lower:
            return [
                f"Identify search queries for: {goal}",
                "Search the web using DuckDuckGo",
                "Extract and clean content from the top source web pages",
                "Analyze and summarize findings",
                "Compile a comprehensive markdown research report"
            ]
        elif "pdf" in goal_lower or "document" in goal_lower or "read" in goal_lower:
            return [
                "Scan and extract text from uploaded PDF files",
                "Analyze document structure and key headers",
                "Summarize PDF content page by page",
                "Answer specific user queries based on document context"
            ]
        else:
            return [
                "Analyze user request context",
                "Lookup relevant memory or file assets",
                "Process requirements using tools",
                "Formulate comprehensive answer"
            ]
