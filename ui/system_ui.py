import streamlit as st
import os
from tools.file_tool import FileTool
from tools.memory_tool import MemoryTool

def render_system_panel(memory_manager):
    """
    Renders the storage explorer, agent memory facts database, and action logs.
    """
    st.markdown(
        "<div class='glass-card'>"
        "<h4>📁 System Storage & Agent Memory</h4>"
        "<p style='font-size: 0.9rem; color: #94A3B8; margin-bottom: 0;'>"
        "Inspect sandboxed files, view facts remembered by the agent, and review real-time execution logs."
        "</p>"
        "</div>",
        unsafe_allow_html=True
    )
    
    # Tools instantiation
    file_tool = FileTool(memory_manager.workspace_path)
    memory_tool = MemoryTool(memory_manager.workspace_path)
    
    tab1, tab2, tab3 = st.tabs(["📁 Workspace Sandbox", "🧠 Memory Facts Database", "📜 Action Logs"])
    
    # ----------------------------------------------------
    # TAB 1: Workspace Sandbox File Manager
    # ----------------------------------------------------
    with tab1:
        st.markdown("### 📁 Workspace Files Sandbox")
        files = file_tool.list_files()
        
        if not files:
            st.info("The sandboxed workspace directory is currently empty.")
        else:
            col1, col2 = st.columns([1, 2])
            with col1:
                selected_file = st.selectbox(
                    "Choose file to inspect/manage",
                    files
                )
                
                # Delete option
                if st.button("🗑️ Delete Selected File"):
                    del_res = file_tool.delete_file(selected_file)
                    st.success(del_res)
                    memory_manager.log_action(f"User deleted workspace file: {selected_file}")
                    st.rerun()
                    
            with col2:
                st.markdown(f"**Viewing: `{selected_file}`**")
                content = file_tool.read_file(selected_file)
                st.code(content, line_numbers=True)
                
        st.markdown("---")
        st.markdown("### ➕ Create a New Sandbox File")
        new_filename = st.text_input("New File Name", placeholder="script.py")
        new_content = st.text_area("File Content", placeholder="print('Hello World')")
        
        if st.button("Save New File"):
            if not new_filename or not new_content:
                st.warning("Please specify both a filename and content.")
            else:
                res = file_tool.create_file(new_filename, new_content)
                st.success(res)
                memory_manager.log_action(f"User created file: {new_filename}")
                st.rerun()

    # ----------------------------------------------------
    # TAB 2: Memory Facts Database
    # ----------------------------------------------------
    with tab2:
        st.markdown("### 🧠 Agent Facts Database")
        facts = memory_tool.list_all_facts()
        
        if not facts:
            st.info("No facts or search records saved in agent memory yet.")
        else:
            # Render facts as a table or raw json
            col1, col2 = st.columns([1, 2])
            with col1:
                selected_key = st.selectbox(
                    "Select Fact Key",
                    list(facts.keys())
                )
                
                # Clear all facts option
                if st.button("🧼 Clear All Facts"):
                    clr_res = memory_tool.clear_memory()
                    st.success(clr_res)
                    memory_manager.log_action("Facts database cleared by user.")
                    st.rerun()
            with col2:
                st.markdown(f"**Val for Key: `{selected_key}`**")
                st.markdown(f"<div class='glass-card'>{facts[selected_key]}</div>", unsafe_allow_html=True)

    # ----------------------------------------------------
    # TAB 3: Action Logs
    # ----------------------------------------------------
    with tab3:
        st.markdown("### 📜 System Execution Logs (`logs/agent.log`)")
        logs = memory_manager.read_logs(max_lines=150)
        
        st.code(logs, language="text")
        
        if st.button("🔄 Refresh Logs"):
            st.rerun()
