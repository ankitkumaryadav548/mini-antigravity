import streamlit as st
import os
import json
from agents.planner import PlannerAgent
from agents.executor import TaskExecutor
from agents.response_generator import ResponseGeneratorAgent

def render_research_panel(client, memory_manager, model, headless):
    """
    Renders the Web Research dashboard screen with progress indicators and planning timeline.
    """
    st.markdown(
        "<div class='glass-card'>"
        "<h4>🔍 Local Web Research Agent</h4>"
        "<p style='font-size: 0.9rem; color: #94A3B8; margin-bottom: 0;'>"
        "Search the web, browse websites via Playwright, extract facts, and compile a comprehensive multi-source Markdown research report."
        "</p>"
        "</div>",
        unsafe_allow_html=True
    )
    
    # Inputs
    topic = st.text_input(
        "Enter your research topic or query",
        placeholder="SpaceX Starship latest launch update 2026 status"
    )
    
    col1, col2 = st.columns([1, 1])
    with col1:
        mode = st.radio(
            "Research Mode",
            ["⚡ Quick Research", "🧠 Deep Research"],
            horizontal=True
        )
    with col2:
        # Detect uploaded PDF if user wants to include it
        upload_dir = os.path.join(memory_manager.workspace_path, "uploads")
        os.makedirs(upload_dir, exist_ok=True)
        pdf_files = [f for f in os.listdir(upload_dir) if f.endswith(".pdf")]
        
        selected_pdf_to_link = None
        if pdf_files:
            selected_pdf_to_link = st.selectbox(
                "Optionally include uploaded PDF context",
                [None] + pdf_files
            )
            
    # Resolve absolute path for linking PDF
    pdf_path = None
    if selected_pdf_to_link:
        pdf_path = os.path.join(upload_dir, selected_pdf_to_link)
        
    if st.button("🏁 Initiate Research Run"):
        if not topic:
            st.warning("Please enter a research topic first.")
            return
            
        # Initialize agents
        planner = PlannerAgent(client)
        executor = TaskExecutor(client, memory_manager)
        response_gen = ResponseGeneratorAgent(client)
        
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 📋 Agent Planning & Execution Logs")
        
        # Timeline and Status containers
        plan_status = st.empty()
        timeline_container = st.empty()
        executor_status = st.empty()
        
        # 1. Generate Task List
        plan_status.markdown("🤖 **Planner Agent:** Generating task breakdown list...")
        tasks = planner.create_plan(topic, model=model)
        
        # If Deep Research, expand the tasks list
        if "deep" in mode.lower() and len(tasks) <= 4:
            tasks.extend([
                "Search the web for cross-reference source validations",
                "Extract detailed summaries from validation pages",
                "Compile key takeaways and limitations of current findings"
            ])
            
        plan_status.markdown("🤖 **Planner Agent:** Task breakdown completed successfully!")
        
        # Display initial task timeline
        tasks_progress = [{"task": t, "status": "pending"} for t in tasks]
        
        def render_timeline(p_list):
            html = "<div style='margin-left: 20px; font-size: 0.95rem; line-height: 2;'>"
            for entry in p_list:
                t_desc = entry["task"]
                stat = entry["status"]
                if stat == "pending":
                    icon = "⚪"
                    text_style = "color: #64748B;"
                elif stat == "running":
                    icon = "⚡"
                    text_style = "color: #00F0FF; font-weight: bold;"
                else: # complete
                    icon = "✅"
                    text_style = "color: #10B981;"
                html += f"<div style='{text_style}'>{icon} {t_desc}</div>"
            html += "</div><br>"
            timeline_container.markdown(html, unsafe_allow_html=True)
            
        render_timeline(tasks_progress)
        
        # 2. Iterate and Execute Tasks
        execution_logs = ""
        findings = ""
        
        for idx, task in enumerate(tasks):
            # Update status to running
            tasks_progress[idx]["status"] = "running"
            render_timeline(tasks_progress)
            executor_status.info(f"Executing: {task}...")
            
            # Execute task
            status_desc, output = executor.execute_task(
                task_description=task,
                model=model,
                headless=headless,
                uploaded_pdf=pdf_path
            )
            
            # Record execution logs
            execution_logs += f"- Step {idx+1}: {task}\n  Result Status: {status_desc}\n"
            findings += f"### Excerpt from '{task}':\n{output}\n\n"
            
            # Update status to complete
            tasks_progress[idx]["status"] = "complete"
            render_timeline(tasks_progress)
            
        executor_status.success("All tasks completed successfully! Compiling final report...")
        
        # 3. Compile final response/report
        with st.spinner("Synthesizing research report details..."):
            try:
                report_text = response_gen.generate_final_response(
                    goal=topic,
                    execution_logs=execution_logs,
                    findings=findings,
                    model=model
                )
                
                plan_status.empty()
                executor_status.empty()
                
                # Show report header
                st.markdown("<hr style='border-color: rgba(255,255,255,0.08);'>", unsafe_allow_html=True)
                st.markdown("### 📊 Compiled Research Report")
                st.markdown(report_text)
                
                # Generate Report File
                fname, fpath, full_report_content = executor.report_tool.generate_report(
                    title=f"Research on {topic}",
                    content=report_text,
                    format_type="Markdown"
                )
                
                # Save to database
                memory_manager.add_report(f"Research on {topic}", report_text, "Markdown")
                
                col1, col2 = st.columns(2)
                with col1:
                    st.download_button(
                        label="📥 Download Markdown Report",
                        data=full_report_content,
                        file_name=fname,
                        mime="text/markdown"
                    )
                with col2:
                    st.download_button(
                        label="📥 Download Text Report",
                        data=full_report_content,
                        file_name=fname.replace(".md", ".txt"),
                        mime="text/plain"
                    )
                    
            except Exception as e:
                st.error(f"Failed to compile report: {str(e)}")
                memory_manager.log_action(f"Report generation error: {str(e)}", "ERROR")
