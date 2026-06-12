import json
import os

class MemoryTool:
    """
    Interface for the agent to save and retrieve key-value facts or short summaries
    to/from a dedicated JSON database.
    """
    def __init__(self, workspace_root="f:\\miniAntigravity"):
        self.filepath = os.path.join(workspace_root, "memory", "agent_memory.json")
        self._ensure_file()

    def _ensure_file(self):
        if not os.path.exists(self.filepath) or os.path.getsize(self.filepath) == 0:
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump({}, f)

    def _load_data(self):
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}

    def _save_data(self, data):
        try:
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4)
            return True
        except Exception:
            return False

    def save_fact(self, key, value):
        """Saves a fact or note."""
        data = self._load_data()
        data[key] = value
        self._save_data(data)
        return f"Fact saved successfully under key: {key}."

    def retrieve_fact(self, key):
        """Retrieves a fact or note by key."""
        data = self._load_data()
        if key in data:
            return data[key]
        return f"No key '{key}' found in agent memory."

    def list_all_facts(self):
        """Lists all facts in key-value format."""
        return self._load_data()

    def clear_memory(self):
        """Clears memory storage."""
        self._save_data({})
        return "Agent memory cleared."
