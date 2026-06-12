import os
import datetime

class ReportTool:
    """
    Compiles text/research summaries into clean downloadable reports.
    Saves outputs to the 'reports/' directory.
    """
    def __init__(self, workspace_root="f:\\miniAntigravity"):
        self.reports_dir = os.path.join(workspace_root, "reports")
        os.makedirs(self.reports_dir, exist_ok=True)

    def generate_report(self, title, content, format_type="Markdown"):
        """
        Creates and saves a report. Returns filename and full report path.
        """
        # Clean title for filename
        safe_title = "".join([c if c.isalnum() or c in (" ", "-", "_") else "" for c in title])
        safe_title = safe_title.replace(" ", "_").lower()
        
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        ext = ".md" if format_type.lower() == "markdown" else ".txt"
        filename = f"report_{safe_title}_{timestamp}{ext}"
        filepath = os.path.join(self.reports_dir, filename)
        
        # Build document header
        header = f"# {title}\n"
        header += f"**Date:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        header += f"**Format:** {format_type}\n"
        header += "=========================================================\n\n"
        
        full_content = header + content
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(full_content)
            return filename, filepath, full_content
        except Exception as e:
            return None, None, f"Error generating report: {str(e)}"
            
    def list_reports(self):
        """Lists reports in the folder."""
        try:
            return [f for f in os.listdir(self.reports_dir) if f.startswith("report_")]
        except Exception:
            return []
