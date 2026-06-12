import streamlit as st
import re
from tools.code_tool import CodeTool

def parse_code_blocks(response_text):
    """
    Utility to extract code blocks and descriptions from the LLM output.
    """
    # Regex to find markdown code blocks
    code_blocks = re.findall(r'```[a-zA-Z]*\n(.*?)```', response_text, re.DOTALL)
    
    # Text without code blocks
    explanation = re.sub(r'```[a-zA-Z]*\n.*?```', '', response_text, flags=re.DOTALL)
    
    code = code_blocks[0] if code_blocks else ""
    return code.strip(), explanation.strip()

def render_code_panel(client, memory_manager, model):
    """
    Renders the Code Generator dashboard screen.
    """
    st.markdown(
        "<div class='glass-card'>"
        "<h4>💻 AI Code Architect</h4>"
        "<p style='font-size: 0.9rem; color: #94A3B8; margin-bottom: 0;'>"
        "Generate fully-commented source code files in Python, C, C++, or Java. Review visual explanations and download scripts instantly."
        "</p>"
        "</div>",
        unsafe_allow_html=True
    )
    
    # Inputs
    col1, col2 = st.columns([1, 3])
    with col1:
        lang = st.selectbox(
            "Language",
            ["Python", "C", "C++", "Java"]
        )
    with col2:
        filename = st.text_input(
            "Destination File Name (Optional)",
            placeholder=f"fibonacci.{'py' if lang == 'Python' else 'java' if lang == 'Java' else 'cpp' if lang == 'C++' else 'c'}"
        )
        
    request = st.text_area(
        "Describe what the code should do",
        placeholder="Create a function that calculates the nth Fibonacci number, optimizing using dynamic programming memoization. Include a main method demonstrating usage."
    )
    
    if st.button("🚀 Generate Code & Architecture"):
        if not request:
            st.warning("Please enter your programming request description.")
            return
            
        with st.spinner(f"Agent writing {lang} code..."):
            try:
                code_tool = CodeTool(client, model=model)
                res = code_tool.generate_code(lang, request)
                
                # Separate code and explanation
                code_content, explanation = parse_code_blocks(res)
                
                if not code_content:
                    # Fallback if no markdown code blocks found
                    code_content = res
                    explanation = "Code generated without structured code tags."
                    
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("### 📝 Code Output")
                
                # Render code with highlighting
                st.code(code_content, language=lang.lower())
                
                st.markdown("### 📘 Explanation & Run Guide")
                st.markdown(explanation)
                
                # Setup default filename if empty
                if not filename:
                    ext = "py" if lang == "Python" else "java" if lang == "Java" else "cpp" if lang == "C++" else "c"
                    filename = f"generated_code.{ext}"
                    
                st.download_button(
                    label=f"📥 Download {filename}",
                    data=code_content,
                    file_name=filename,
                    mime="text/plain"
                )
                
                # Save file in sandbox workspace/
                sandbox_dir = os.path.join(memory_manager.workspace_path, "workspace")
                os.makedirs(sandbox_dir, exist_ok=True)
                safe_filepath = os.path.join(sandbox_dir, filename)
                with open(safe_filepath, 'w', encoding='utf-8') as f:
                    f.write(code_content)
                    
                st.success(f"Code file auto-saved to workspace sandbox as '{filename}'!")
                memory_manager.log_action(f"Generated {lang} code. Saved file '{filename}' to sandbox.")
                
            except Exception as e:
                st.error(f"Failed to generate code: {str(e)}")
                memory_manager.log_action(f"Code generation error: {str(e)}", "ERROR")
