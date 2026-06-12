import streamlit as st
import os
from tools.pdf_tool import PDFTool

def render_pdf_panel(client, memory_manager, model):
    """
    Renders the PDF processing board, supporting upload, summarization, notes generation,
    flashcards, and Q&A.
    """
    st.markdown(
        "<div class='glass-card'>"
        "<h4>📄 Document Intel & PDF Chatbot</h4>"
        "<p style='font-size: 0.9rem; color: #94A3B8; margin-bottom: 0;'>"
        "Upload local PDF documents, compile summaries, extract notes, generate flashcards, or query pages directly using local AI."
        "</p>"
        "</div>",
        unsafe_allow_html=True
    )
    
    # Upload folder
    upload_dir = os.path.join(memory_manager.workspace_path, "uploads")
    os.makedirs(upload_dir, exist_ok=True)
    
    # Multi-file uploader
    uploaded_files = st.file_uploader(
        "Select PDF documents to upload",
        type=["pdf"],
        accept_multiple_files=True
    )
    
    # Save files to uploads folder
    if uploaded_files:
        for uf in uploaded_files:
            target_path = os.path.join(upload_dir, uf.name)
            if not os.path.exists(target_path):
                with open(target_path, 'wb') as f:
                    f.write(uf.read())
                memory_manager.log_action(f"PDF uploaded and saved: {uf.name}")
                st.toast(f"Uploaded {uf.name} successfully!")

    # Check for existing PDFs
    existing_pdfs = [f for f in os.listdir(upload_dir) if f.endswith(".pdf")]
    
    if not existing_pdfs:
        st.info("No documents uploaded yet. Upload a PDF above to begin.")
        return
        
    st.markdown("### 🔍 Analyze Documents")
    
    # File selection dropdown
    selected_pdf_name = st.selectbox(
        "Choose PDF for execution",
        existing_pdfs
    )
    
    selected_pdf_path = os.path.abspath(os.path.join(upload_dir, selected_pdf_name))
    
    # Create PDF Tool instance
    pdf_tool = PDFTool(client, model=model)
    
    # Actions layout
    col1, col2, col3, col4 = st.columns(4)
    
    action = None
    with col1:
        if st.button("📝 Summarize Document", use_container_width=True):
            action = "summarize"
    with col2:
        if st.button("🔑 Key Points", use_container_width=True):
            action = "key_points"
    with col3:
        if st.button("📚 Study Notes", use_container_width=True):
            action = "study_notes"
    with col4:
        if st.button("📇 Flashcards", use_container_width=True):
            action = "flashcards"
            
    # Process standard actions
    if action:
        with st.spinner(f"Agent processing PDF with model {model}..."):
            try:
                if action == "summarize":
                    res = pdf_tool.summarize(selected_pdf_path)
                    title_res = f"Summary of {selected_pdf_name}"
                elif action == "key_points":
                    res = pdf_tool.extract_key_points(selected_pdf_path)
                    title_res = f"Key Points: {selected_pdf_name}"
                elif action == "study_notes":
                    res = pdf_tool.generate_study_notes(selected_pdf_path)
                    title_res = f"Study Notes: {selected_pdf_name}"
                else:
                    res = pdf_tool.generate_flashcards(selected_pdf_path)
                    title_res = f"Flashcards: {selected_pdf_name}"
                
                # Show results in a glassy container
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown(
                    f"<div class='glass-card'>"
                    f"<h5>✨ Result for: {title_res}</h5>"
                    f"<hr style='border-color: rgba(255,255,255,0.08);'>"
                    f"</div>",
                    unsafe_allow_html=True
                )
                st.write(res)
                
                # Download button
                st.download_button(
                    label="📥 Download Results",
                    data=res,
                    file_name=f"{action}_{selected_pdf_name.replace('.pdf', '')}.md",
                    mime="text/markdown"
                )
                
                # Log event
                memory_manager.log_action(f"Completed PDF action: '{action}' on {selected_pdf_name}")
                
            except Exception as e:
                st.error(f"Error executing analysis: {str(e)}")
                memory_manager.log_action(f"Error on PDF action '{action}': {str(e)}", "ERROR")
                
    st.markdown("---")
    
    # Custom Question answering
    st.markdown("### 💬 Ask Questions About Document")
    user_q = st.text_input(
        "Ask a specific query regarding the document context",
        placeholder="What is the main objective discussed in this PDF?"
    )
    
    if st.button("Ask Agent"):
        if not user_q:
            st.warning("Please enter a question first.")
            return
            
        with st.spinner("Agent scanning document text context..."):
            try:
                answer = pdf_tool.answer_question(selected_pdf_path, user_q)
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown(
                    f"<div class='glass-card'>"
                    f"<strong>Question:</strong> {user_q}<br><br>"
                    f"<strong>Answer:</strong><br>{answer}"
                    f"</div>",
                    unsafe_allow_html=True
                )
                memory_manager.log_action(f"Answered PDF query: '{user_q}' on {selected_pdf_name}")
            except Exception as e:
                st.error(f"Failed to resolve question: {str(e)}")
                memory_manager.log_action(f"PDF Q&A error: {str(e)}", "ERROR")
