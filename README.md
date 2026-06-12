# Mini Antigravity AI Agent Platform

Mini Antigravity is a complete, production-quality local AI Agent Platform built with Streamlit, Ollama, Playwright, BeautifulSoup4, and PyPDF. It runs entirely on your local machine using free, open-source tools and LLMs.

## Features

1. **💬 Chat Assistant**: A ChatGPT-style multi-turn chat assistant with streaming response support, conversation history management, and chat export/clear tools.
2. **📄 PDF Chatbot**: Upload multiple PDF documents, summarize pages, extract key findings, generate study flashcards, and ask context-aware questions.
3. **🔍 Web Research Agent**: Automatically search the web (via DuckDuckGo) and browse top results to compile multi-source deep research reports.
4. **🌐 Browser Automation**: Run browser jobs (via Playwright) to navigate to web pages, extract content, and demonstrate filling out forms.
5. **💻 Code Generator**: Generate syntactically clean scripts (Python, C, C++, Java), view full explanations, and download files directly.
6. **📁 File Management**: Securely create, view, update, and delete files inside your workspace.
7. **🧠 Memory System**: View and query short-term task plans and long-term research records stored in JSON format.
8. **📊 Planner & Visual Logs**: Understand the planning steps of the agent as it breaks down goals and uses registered tools in a visual pipeline.

## Prerequisites

- **Python 3.10+** installed.
- **Ollama** installed and running on `http://localhost:11434`.
- A local LLM pulled via Ollama (we recommend `tinyllama` and `phi3:mini`):
  ```bash
  ollama pull tinyllama
  ollama pull phi3:mini
  ```

## Installation

1. Clone or copy the project files to your directory.
2. Create and activate a Python virtual environment:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```
4. Install Playwright browser dependencies:
   ```bash
   playwright install chromium
   ```

## Running the Application

Start the Streamlit application:
```bash
streamlit run app.py
```
Open the provided local URL (usually `http://localhost:8501`) in your browser.

## Project Structure

```
mini-antigravity/
├── app.py                     # Streamlit Main Launcher
├── requirements.txt           # Python dependencies
├── README.md                  # Documentation
├── .gitignore                 # Files to ignore in Git
├── agents/                    # Core Agent Logic
│   ├── planner.py             # Task Decomposition Agent
│   ├── executor.py            # Tool Execution & Routing
│   ├── memory_manager.py      # Conversation & Task Memory
│   └── response_generator.py  # Response Synthesis
├── tools/                     # Modular Tools Registry
│   ├── search_tool.py         # DuckDuckGo Search
│   ├── browser_tool.py        # Playwright Scraping
│   ├── pdf_tool.py            # PDF Text Processing
│   ├── code_tool.py           # Code Generation Prompting
│   ├── file_tool.py           # Workspace Safe File Manager
│   ├── report_tool.py         # Markdown/TXT Report Maker
│   └── memory_tool.py         # Key-Value Memory Store
└── ui/                        # Dashboard Layout & Screen Components
    ├── dashboard.py           # Design System & Main Screen Layout
    ├── chat_ui.py             # Chat Panel
    ├── pdf_ui.py              # PDF Panel
    ├── research_ui.py         # Web Research Agent Visual Console
    └── code_ui.py             # Code Generator Screen
```
