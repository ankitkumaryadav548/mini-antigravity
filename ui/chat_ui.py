import streamlit as st
import json

def render_chat_panel(client, memory_manager, model):
    """
    Renders the ChatGPT-style conversation view with full history and streaming support.
    """
    # Header card
    st.markdown(
        "<div class='glass-card'>"
        "<h4>💬 Interactive Local Chat Assistant</h4>"
        "<p style='font-size: 0.9rem; color: #94A3B8; margin-bottom: 0;'>"
        "Chat with your local Ollama models. Your conversations are saved locally in the memory directory."
        "</p>"
        "</div>",
        unsafe_allow_html=True
    )
    
    # Load conversation history
    history = memory_manager.load_conversations()
    
    # Render chat messages using custom containers or native chat widgets styled with CSS
    for message in history:
        role = message["role"]
        content = message["content"]
        
        # Determine class based on role
        bubble_class = "chat-user" if role == "user" else "chat-assistant"
        role_label = "👤 You" if role == "user" else "🤖 Mini Antigravity"
        
        # Display message bubble
        st.markdown(
            f"<div class='chat-bubble {bubble_class}'>"
            f"<strong>{role_label}</strong><br>"
            f"<div style='margin-top: 5px; white-space: pre-wrap;'>{content}</div>"
            f"</div>",
            unsafe_allow_html=True
        )

    # Chat input box
    if prompt := st.chat_input("Enter your message to start chatting..."):
        # Render User Message immediately
        st.markdown(
            f"<div class='chat-bubble chat-user'>"
            f"<strong>👤 You</strong><br>"
            f"<div style='margin-top: 5px; white-space: pre-wrap;'>{prompt}</div>"
            f"</div>",
            unsafe_allow_html=True
        )
        
        # Save user message to history
        history.append({"role": "user", "content": prompt})
        memory_manager.save_conversations(history)
        memory_manager.log_action(f"User sent chat prompt: '{prompt[:40]}...'")

        # Stream assistant response
        bubble_placeholder = st.empty()
        full_response = ""
        
        # Convert history format for Ollama chat endpoint
        chat_messages = []
        for msg in history:
            chat_messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
            
        try:
            # Render response container with blinking cursor
            stream_gen = client.chat(model=model, messages=chat_messages, stream=True)
            for chunk in stream_gen:
                full_response += chunk
                bubble_placeholder.markdown(
                    f"<div class='chat-bubble chat-assistant'>"
                    f"<strong>🤖 Mini Antigravity</strong><br>"
                    f"<div style='margin-top: 5px; white-space: pre-wrap;'>{full_response}▌</div>"
                    f"</div>",
                    unsafe_allow_html=True
                )
                
            # Render final static output without cursor
            bubble_placeholder.markdown(
                f"<div class='chat-bubble chat-assistant'>"
                f"<strong>🤖 Mini Antigravity</strong><br>"
                f"<div style='margin-top: 5px; white-space: pre-wrap;'>{full_response}</div>"
                f"</div>",
                unsafe_allow_html=True
            )
            
            # Save assistant response to history
            history.append({"role": "assistant", "content": full_response})
            memory_manager.save_conversations(history)
            
        except Exception as e:
            error_msg = f"Chat Error: {str(e)}"
            bubble_placeholder.markdown(
                f"<div class='chat-bubble chat-assistant' style='border: 1px solid rgba(239, 68, 68, 0.4);'>"
                f"<strong>🤖 System Alert</strong><br>"
                f"<div style='margin-top: 5px; color: #EF4444;'>{error_msg}</div>"
                f"</div>",
                unsafe_allow_html=True
            )
            memory_manager.log_action(error_msg, "ERROR")
            
        # Refresh screen to update visual ordering
        st.rerun()
        
    # Export panel options
    if history:
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2 = st.columns([1, 1])
        
        # Generate Markdown version
        markdown_str = f"# Conversation Logs\nGenerated: {model}\n\n"
        for msg in history:
            lbl = "User" if msg["role"] == "user" else "Assistant"
            markdown_str += f"### {lbl}\n{msg['content']}\n\n"
            
        with col1:
            st.download_button(
                label="📥 Export Chat logs (Markdown)",
                data=markdown_str,
                file_name="antigravity_chat.md",
                mime="text/markdown",
                key="dl_chat_md"
            )
        with col2:
            st.download_button(
                label="📥 Export Chat database (JSON)",
                data=json.dumps(history, indent=4),
                file_name="antigravity_chat.json",
                mime="application/json",
                key="dl_chat_json"
            )
