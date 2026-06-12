import os
import json
import datetime

class MemoryManager:
    """
    Manages long-term and short-term memory stored in local JSON files
    and handles global agent logging.
    """
    def __init__(self, workspace_path="f:\\miniAntigravity"):
        self.workspace_path = workspace_path
        self.memory_dir = os.path.join(workspace_path, "memory")
        self.logs_dir = os.path.join(workspace_path, "logs")
        
        # Ensure directories exist
        os.makedirs(self.memory_dir, exist_ok=True)
        os.makedirs(self.logs_dir, exist_ok=True)
        
        # Define file paths
        self.conversations_path = os.path.join(self.memory_dir, "conversations.json")
        self.tasks_path = os.path.join(self.memory_dir, "tasks.json")
        self.reports_path = os.path.join(self.memory_dir, "reports.json")
        self.log_file_path = os.path.join(self.logs_dir, "agent.log")
        
        # Initialize empty JSON files if not present
        self._init_json_file(self.conversations_path, [])
        self._init_json_file(self.tasks_path, [])
        self._init_json_file(self.reports_path, [])

    def _init_json_file(self, path, default_value):
        if not os.path.exists(path) or os.path.getsize(path) == 0:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(default_value, f, indent=4)

    def log_action(self, action_message, level="INFO"):
        """Logs an event to the local logs folder."""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {action_message}\n"
        with open(self.log_file_path, 'a', encoding='utf-8') as f:
            f.write(log_entry)

    def load_conversations(self):
        """Loads and returns conversation history."""
        try:
            with open(self.conversations_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.log_action(f"Failed to load conversations: {str(e)}", "ERROR")
            return []

    def save_conversations(self, conversations):
        """Saves updated conversation history."""
        try:
            with open(self.conversations_path, 'w', encoding='utf-8') as f:
                json.dump(conversations, f, indent=4)
        except Exception as e:
            self.log_action(f"Failed to save conversations: {str(e)}", "ERROR")

    def load_tasks(self):
        """Loads and returns task lists."""
        try:
            with open(self.tasks_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.log_action(f"Failed to load tasks: {str(e)}", "ERROR")
            return []

    def save_tasks(self, tasks):
        """Saves updated tasks."""
        try:
            with open(self.tasks_path, 'w', encoding='utf-8') as f:
                json.dump(tasks, f, indent=4)
        except Exception as e:
            self.log_action(f"Failed to save tasks: {str(e)}", "ERROR")

    def load_reports(self):
        """Loads and returns saved reports."""
        try:
            with open(self.reports_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.log_action(f"Failed to load reports: {str(e)}", "ERROR")
            return []

    def save_reports(self, reports):
        """Saves updated reports."""
        try:
            with open(self.reports_path, 'w', encoding='utf-8') as f:
                json.dump(reports, f, indent=4)
        except Exception as e:
            self.log_action(f"Failed to save reports: {str(e)}", "ERROR")

    def add_report(self, title, content, report_type="Markdown"):
        """Utility to append a new report metadata entry."""
        reports = self.load_reports()
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        reports.append({
            "title": title,
            "timestamp": timestamp,
            "type": report_type,
            "content": content
        })
        self.save_reports(reports)
        self.log_action(f"Report '{title}' saved successfully.")

    def read_logs(self, max_lines=100):
        """Reads recent lines from the log file."""
        if not os.path.exists(self.log_file_path):
            return "No logs available yet."
        try:
            with open(self.log_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                return "".join(lines[-max_lines:])
        except Exception as e:
            return f"Error reading logs: {str(e)}"
