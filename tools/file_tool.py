import os

class FileTool:
    """
    Safe file manager restricted to the 'workspace/' subfolder.
    Protects against directory traversal.
    """
    def __init__(self, workspace_root="f:\\miniAntigravity"):
        self.sandbox_dir = os.path.join(workspace_root, "workspace")
        os.makedirs(self.sandbox_dir, exist_ok=True)
        
    def _get_safe_path(self, relative_path):
        """Resolves path and checks if it stays within sandbox_dir."""
        # Sanitize path to prevent traversal tricks
        normalized_rel = os.path.normpath(relative_path)
        if normalized_rel.startswith("..") or os.path.isabs(normalized_rel):
            # Block relative traversal or absolute routes outside
            return None
        
        target_path = os.path.abspath(os.path.join(self.sandbox_dir, normalized_rel))
        if target_path.startswith(os.path.abspath(self.sandbox_dir)):
            return target_path
        return None

    def create_file(self, filename, content):
        """Creates a file with specified content."""
        path = self._get_safe_path(filename)
        if not path:
            return "Security Error: Blocked path traversal attempt."
        try:
            # Ensure parent directories exist within workspace sandbox
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            return f"Success: File '{filename}' created inside sandbox."
        except Exception as e:
            return f"Error creating file: {str(e)}"

    def read_file(self, filename):
        """Reads content from a file."""
        path = self._get_safe_path(filename)
        if not path:
            return "Security Error: Blocked path traversal attempt."
        if not os.path.exists(path):
            return f"Error: File '{filename}' does not exist."
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return f"Error reading file: {str(e)}"

    def update_file(self, filename, content):
        """Appends content to or replaces content of a file."""
        path = self._get_safe_path(filename)
        if not path:
            return "Security Error: Blocked path traversal attempt."
        if not os.path.exists(path):
            return f"Error: File '{filename}' does not exist. Use Create File."
        try:
            with open(path, 'a', encoding='utf-8') as f:
                f.write("\n" + content)
            return f"Success: File '{filename}' updated."
        except Exception as e:
            return f"Error updating file: {str(e)}"

    def delete_file(self, filename):
        """Deletes a file."""
        path = self._get_safe_path(filename)
        if not path:
            return "Security Error: Blocked path traversal attempt."
        if not os.path.exists(path):
            return f"Error: File '{filename}' does not exist."
        try:
            os.remove(path)
            return f"Success: File '{filename}' deleted."
        except Exception as e:
            return f"Error deleting file: {str(e)}"

    def list_files(self):
        """Lists files inside the sandbox workspace."""
        try:
            files_list = []
            for root, dirs, files in os.walk(self.sandbox_dir):
                for file in files:
                    rel_path = os.relpath(os.path.join(root, file), self.sandbox_dir)
                    files_list.append(rel_path)
            return files_list
        except Exception as e:
            return [f"Error listing files: {str(e)}"]
