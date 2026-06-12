import re
import os
from tools.search_tool import run_web_search
from tools.browser_tool import scrape_url
from tools.pdf_tool import PDFTool
from tools.code_tool import CodeTool
from tools.file_tool import FileTool
from tools.report_tool import ReportTool
from tools.memory_tool import MemoryTool
from agents.ollama_client import OllamaClient
from agents.memory_manager import MemoryManager

class TaskExecutor:
    """
    Orchestrates tool routing, argument extraction, and tool execution.
    """
    def __init__(self, client: OllamaClient, memory_manager: MemoryManager, workspace_root="f:\\miniAntigravity"):
        self.client = client
        self.memory_manager = memory_manager
        self.workspace_root = workspace_root
        
        # Instantiate tools
        self.pdf_tool = PDFTool(client)
        self.code_tool = CodeTool(client)
        self.file_tool = FileTool(workspace_root)
        self.report_tool = ReportTool(workspace_root)
        self.memory_tool = MemoryTool(workspace_root)

    def route_task(self, task_description):
        """
        Routes the task to the appropriate tool using keyword heuristics.
        """
        task_lower = task_description.lower()
        
        if any(w in task_lower for w in ["search", "find", "google", "lookup", "query", "duckduckgo", "web search"]):
            return "search_tool"
        elif any(w in task_lower for w in ["browse", "navigate", "open url", "scrape url", "open website", "click", "extract content"]):
            return "browser_tool"
        elif any(w in task_lower for w in ["pdf", "document", "extract text from pdf", "summarize pdf", "read pdf"]):
            return "pdf_tool"
        elif any(w in task_lower for w in ["code", "python", "java", "c++", "c code", "write script", "develop program"]):
            return "code_tool"
        elif any(w in task_lower for w in ["file", "save file", "create file", "write file", "read file", "delete file"]):
            return "file_tool"
        elif any(w in task_lower for w in ["report", "save report", "generate report", "markdown report"]):
            return "report_tool"
        elif any(w in task_lower for w in ["memory", "save fact", "retrieve fact", "remember"]):
            return "memory_tool"
        else:
            return "chat_only"

    def extract_argument(self, task, instruction, model="tinyllama"):
        """
        Extracts tool parameters (e.g. search query, URL) using Ollama.
        """
        prompt = (
            f"Given the task description: '{task}'\n"
            f"Your job is to extract the argument according to this instruction: '{instruction}'\n"
            f"Respond with ONLY the extracted value. Do not write full sentences or greetings.\n"
            f"Extracted Value:"
        )
        val = self.client.generate(
            model=model,
            prompt=prompt,
            system_prompt="You are a precise data extractor. Extract only the requested item.",
            options={"temperature": 0.1}
        )
        return val.strip()

    def execute_task(self, task_description, model="tinyllama", headless=True, uploaded_pdf=None):
        """
        Routes and executes the task. Returns a status message and the execution results.
        """
        tool = self.route_task(task_description)
        self.memory_manager.log_action(f"Routing task '{task_description}' to {tool}")
        
        try:
            if tool == "search_tool":
                query = self.extract_argument(task_description, "Extract the web search query keywords.", model)
                if not query:
                    # Heuristic fallback if LLM extraction returned empty
                    query = task_description.replace("Search", "").replace("search", "").strip()
                
                self.memory_manager.log_action(f"Running web search for: '{query}'")
                search_results = run_web_search(query)
                formatted = ""
                for i, r in enumerate(search_results):
                    formatted += f"{i+1}. **{r['title']}**\nURL: {r['link']}\nSnippet: {r['snippet']}\n\n"
                
                # Auto-save findings to memory
                self.memory_tool.save_fact(f"search_result_{query[:20]}", formatted)
                return f"Successfully ran web search for '{query}'", formatted

            elif tool == "browser_tool":
                # Find URL using regex
                url_match = re.search(r'https?://[^\s]+', task_description)
                if url_match:
                    url = url_match.group(0)
                else:
                    url = self.extract_argument(task_description, "Extract the absolute website URL starting with http or https.", model)
                
                if not url.startswith("http"):
                    return f"Failed: Invalid URL extracted '{url}'", ""
                    
                self.memory_manager.log_action(f"Scraping URL: {url} (headless={headless})")
                scrape_res = scrape_url(url, headless=headless)
                
                if "error" in scrape_res:
                    return f"Scraping failed: {scrape_res['error']}", ""
                    
                content = f"Title: {scrape_res['title']}\n\nContent Excerpt:\n{scrape_res['text']}"
                self.memory_tool.save_fact(f"scrape_{url[:30]}", content)
                return f"Scraped site '{scrape_res['title']}' successfully.", content

            elif tool == "pdf_tool":
                if not uploaded_pdf or not os.path.exists(uploaded_pdf):
                    return "Failed: No PDF file has been uploaded or found.", ""
                
                self.pdf_tool.model = model
                task_lower = task_description.lower()
                
                if "summarize" in task_lower:
                    self.memory_manager.log_action(f"Summarizing PDF: {uploaded_pdf}")
                    res = self.pdf_tool.summarize(uploaded_pdf)
                elif "key point" in task_lower or "points" in task_lower:
                    self.memory_manager.log_action(f"Extracting key points from PDF: {uploaded_pdf}")
                    res = self.pdf_tool.extract_key_points(uploaded_pdf)
                elif "study note" in task_lower or "notes" in task_lower:
                    self.memory_manager.log_action(f"Generating study notes for PDF: {uploaded_pdf}")
                    res = self.pdf_tool.generate_study_notes(uploaded_pdf)
                elif "flashcard" in task_lower:
                    self.memory_manager.log_action(f"Generating flashcards for PDF: {uploaded_pdf}")
                    res = self.pdf_tool.generate_flashcards(uploaded_pdf)
                else:
                    # Perform Q&A
                    question = self.extract_argument(task_description, "Extract the question the user is asking about the document.", model)
                    self.memory_manager.log_action(f"Answering question about PDF: '{question}'")
                    res = self.pdf_tool.answer_question(uploaded_pdf, question)
                    
                return "Successfully completed PDF analysis.", res

            elif tool == "code_tool":
                lang = "python"
                for l in ["python", "c++", "java", "c"]:
                    if l in task_description.lower():
                        lang = l
                        break
                        
                request = self.extract_argument(task_description, "Extract the code request requirements.", model)
                self.memory_manager.log_action(f"Generating code for language={lang}, request={request}")
                
                self.code_tool.model = model
                res = self.code_tool.generate_code(lang, request)
                return "Code generated successfully.", res

            elif tool == "file_tool":
                # Detect action
                task_lower = task_description.lower()
                filename = self.extract_argument(task_description, "Extract the relative file path or filename.", model)
                
                if "create" in task_lower or "write" in task_lower:
                    content = self.extract_argument(task_description, "Extract the exact contents to write in the file.", model)
                    res = self.file_tool.create_file(filename, content)
                elif "read" in task_lower:
                    res = self.file_tool.read_file(filename)
                elif "update" in task_lower or "append" in task_lower:
                    content = self.extract_argument(task_description, "Extract the content to append.", model)
                    res = self.file_tool.update_file(filename, content)
                elif "delete" in task_lower or "remove" in task_lower:
                    res = self.file_tool.delete_file(filename)
                else:
                    res = f"Unknown file action in task: {task_description}"
                    
                return f"File Agent Action: {res}", res

            elif tool == "report_tool":
                title = self.extract_argument(task_description, "Extract the report title.", model)
                content = self.extract_argument(task_description, "Extract the text content or facts to include in the report.", model)
                
                fmt = "Markdown"
                if "txt" in task_description.lower() or "text" in task_description.lower():
                    fmt = "TXT"
                    
                self.memory_manager.log_action(f"Generating report: {title} in {fmt} format.")
                fname, fpath, full_content = self.report_tool.generate_report(title, content, fmt)
                
                if fname:
                    # Track in memory list
                    self.memory_manager.add_report(title, full_content, fmt)
                    return f"Successfully generated report: {fname}", full_content
                else:
                    return f"Failed to generate report: {full_content}", ""

            elif tool == "memory_tool":
                task_lower = task_description.lower()
                key = self.extract_argument(task_description, "Extract the memory key.", model)
                
                if "save" in task_lower or "remember" in task_lower or "store" in task_lower:
                    val = self.extract_argument(task_description, "Extract the value or fact to store.", model)
                    res = self.memory_tool.save_fact(key, val)
                elif "retrieve" in task_lower or "get" in task_lower or "lookup" in task_lower:
                    res = self.memory_tool.retrieve_fact(key)
                else:
                    res = "Unknown memory action."
                    
                return f"Memory tool action completed: {res}", res

            else:
                # chat_only - directly answer using LLM
                self.memory_manager.log_action("Running chat generator fallback.")
                res = self.client.generate(
                    model=model,
                    prompt=task_description,
                    system_prompt="You are Mini Antigravity, a helpful local AI agent.",
                    options={"temperature": 0.3}
                )
                return "Processed query.", res
                
        except Exception as e:
            err_msg = f"Error executing task with {tool}: {str(e)}"
            self.memory_manager.log_action(err_msg, "ERROR")
            return f"Error: {str(e)}", ""
