import streamlit as st
import os

# Set page configuration at the very top
st.set_page_config(
    page_title="Mini Antigravity - Local AI Agent Platform",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Core imports
from agents.ollama_client import OllamaClient
from agents.memory_manager import MemoryManager
from ui.dashboard import apply_custom_css, render_sidebar
from ui.chat_ui import render_chat_panel
from ui.pdf_ui import render_pdf_panel
from ui.code_ui import render_code_panel
from ui.research_ui import render_research_panel
from ui.system_ui import render_system_panel

def main():
    # 1. Initialize Memory manager (which auto-creates folders)
    workspace_path = "f:\\miniAntigravity"
    memory_manager = MemoryManager(workspace_path)
    
    # 2. Initialize Ollama Client
    client = OllamaClient()
    
    # 3. Apply modern styling sheet
    apply_custom_css()
    
    # Log startup
    memory_manager.log_action("Mini Antigravity App launcher started.")
    
    # 4. Render Sidebar and retrieve configuration parameters
    selected_model, visible_browser = render_sidebar(client, memory_manager)
    headless = not visible_browser
    
    # Check Ollama connection status
    ollama_ok = client.check_connection()
    
    # 5. Render Main Header
    st.markdown(
        "<h1 class='gradient-header'>⚡ Mini Antigravity</h1>"
        "<p style='font-size: 1.15rem; color: #94A3B8; margin-top: -10px; margin-bottom: 25px;'>"
        "Your local-first, production-quality AI Agent Platform for Chat, Deep Research, PDF Intel, and Code Generation."
        "</p>",
        unsafe_allow_html=True
    )
    
    if not ollama_ok:
        # Show setup guide if local Ollama is offline
        st.markdown(
            "<div class='glass-card' style='border: 1px solid rgba(239, 68, 68, 0.4);'>"
            "<h4 style='color: #EF4444; margin-top: 0;'>⚠️ Local Ollama Server Offline</h4>"
            "<p>Mini Antigravity runs entirely on your local hardware. To get started, please follow these steps:</p>"
            "<ol>"
            "<li>Install Ollama from <a href='https://ollama.com' target='_blank' style='color: #00F0FF;'>ollama.com</a>.</li>"
            "<li>Start the Ollama application on your computer.</li>"
            "<li>Open a command prompt and pull the default model:<br>"
            "<code>ollama pull tinyllama</code></li>"
            "<li>Refresh this browser page.</li>"
            "</ol>"
            "</div>",
            unsafe_allow_html=True
        )
        return
        
    # 6. Setup Dashboard Tabs
    tab_chat, tab_research, tab_pdf, tab_code, tab_system = st.tabs([
        "💬 Chat Assistant",
        "🔍 Research Agent",
        "📄 PDF Chatbot",
        "💻 Code Architect",
        "📁 System & Storage"
    ])
    
    # Renders corresponding tab contents
    with tab_chat:
        render_chat_panel(client, memory_manager, selected_model)
        
    with tab_research:
        render_research_panel(client, memory_manager, selected_model, headless)
        
    with tab_pdf:
        render_pdf_panel(client, memory_manager, selected_model)
        
    with tab_code:
        render_code_panel(client, memory_manager, selected_model)
        
    with tab_system:
        render_system_panel(memory_manager)

if __name__ == "__main__":
    main()
