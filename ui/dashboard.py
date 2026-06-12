import streamlit as st

def apply_custom_css():
    """
    Injects global CSS to style the Streamlit app with a premium, glassy dark theme.
    """
    theme_css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Base configuration */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main container background */
    .stApp {
        background: linear-gradient(135deg, #090B10 0%, #111625 100%);
        color: #E2E8F0;
    }
    
    /* Glass cards */
    .glass-card {
        background: rgba(22, 28, 45, 0.6);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }
    
    /* Accent glow text */
    .glow-text {
        color: #00F0FF;
        text-shadow: 0 0 10px rgba(0, 240, 255, 0.3);
        font-weight: 700;
    }
    
    /* Gradient Headers */
    .gradient-header {
        background: linear-gradient(90deg, #00F0FF 0%, #8A2BE2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.8rem;
        margin-bottom: 10px;
    }
    
    /* Custom button styling */
    div.stButton > button {
        background: linear-gradient(90deg, #00F0FF 0%, #0072FF 100%);
        color: #FFFFFF;
        border: none;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0, 240, 255, 0.2);
    }
    
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0, 240, 255, 0.4);
        color: #FFFFFF;
    }
    
    /* Chat layout styling */
    .chat-bubble {
        padding: 16px;
        border-radius: 12px;
        margin-bottom: 12px;
        max-width: 85%;
        line-height: 1.5;
        box-shadow: 0 4px 10px rgba(0,0,0,0.15);
    }
    
    .chat-user {
        background: rgba(0, 114, 255, 0.15);
        border: 1px solid rgba(0, 114, 255, 0.3);
        margin-left: auto;
        color: #F8FAFC;
    }
    
    .chat-assistant {
        background: rgba(30, 41, 59, 0.8);
        border: 1px solid rgba(255, 255, 255, 0.08);
        margin-right: auto;
        color: #F1F5F9;
    }
    
    /* Sidebar styling override */
    section[data-testid="stSidebar"] {
        background-color: #080A10 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.06);
    }
    
    /* Custom labels and headers */
    h1, h2, h3 {
        color: #FFFFFF;
    }
    
    /* Sidebar header */
    .sidebar-header {
        font-size: 1.2rem;
        font-weight: 700;
        color: #00F0FF;
        margin-bottom: 20px;
        text-align: center;
        border-bottom: 1px solid rgba(255,255,255,0.08);
        padding-bottom: 10px;
    }
    
    /* Code block container tweaks */
    div[data-testid="stMarkdownContainer"] pre {
        background-color: #0D1117 !important;
        border: 1px solid rgba(255,255,255,0.05);
        border-radius: 8px;
    }
    </style>
    """
    st.markdown(theme_css, unsafe_allow_html=True)

def render_sidebar(client, memory_manager):
    """
    Renders the platform sidebar options and metadata tools.
    """
    st.sidebar.markdown(
        "<div class='sidebar-header'>⚡ MINI ANTIGRAVITY</div>", 
        unsafe_allow_html=True
    )
    
    # Section 1: Connection & Model Selector
    st.sidebar.markdown("### 🤖 Model Selection")
    
    connected = client.check_connection()
    if connected:
        st.sidebar.success("Ollama Status: Connected")
        available_models = client.get_models()
        if not available_models:
            st.sidebar.warning("No models found! Run 'ollama pull tinyllama'")
            available_models = ["tinyllama"]
        
        # Select Model (prefer tinyllama as default if present)
        default_index = 0
        if "tinyllama:latest" in available_models:
            default_index = available_models.index("tinyllama:latest")
        elif "tinyllama" in available_models:
            default_index = available_models.index("tinyllama")
            
        selected_model = st.sidebar.selectbox(
            "Select LLM Model",
            available_models,
            index=default_index
        )
    else:
        st.sidebar.error("Ollama Status: Disconnected")
        st.sidebar.info("Please run Ollama locally on http://localhost:11434")
        selected_model = "tinyllama"
        
    st.sidebar.markdown("---")
    
    # Section 2: Enabled Tools
    st.sidebar.markdown("### 🛠️ Registered Tools")
    st.sidebar.checkbox("DuckDuckGo Web Search", value=True, disabled=True)
    st.sidebar.checkbox("Playwright Browser Scraper", value=True, disabled=True)
    st.sidebar.checkbox("PyPDF Document Reader", value=True, disabled=True)
    st.sidebar.checkbox("Local Code Writer", value=True, disabled=True)
    st.sidebar.checkbox("Safe Workspace File Agent", value=True, disabled=True)
    st.sidebar.checkbox("JSON System Memory Tool", value=True, disabled=True)
    
    # Visible Browser Option
    visible_browser = st.sidebar.toggle("Show Visible Browser (Playwright)", value=False)
    
    st.sidebar.markdown("---")
    
    # Section 3: Clean Storage Tools
    st.sidebar.markdown("### ⚙️ System Controls")
    
    if st.sidebar.button("Clear Conversation History"):
        memory_manager.save_conversations([])
        st.sidebar.success("Conversations reset.")
        st.rerun()
        
    if st.sidebar.button("Clear Log Entries"):
        if os.path.exists(memory_manager.log_file_path):
            os.remove(memory_manager.log_file_path)
            memory_manager.log_action("Logs cleared by user request.")
            st.sidebar.success("System logs cleared.")
            st.rerun()
            
    st.sidebar.markdown(
        "<div style='text-align: center; font-size: 0.8rem; color: #64748B; margin-top: 40px;'>"
        "Mini Antigravity v1.0.0<br>© 2026 DeepMind Team"
        "</div>",
        unsafe_allow_html=True
    )
    
    return selected_model, visible_browser
