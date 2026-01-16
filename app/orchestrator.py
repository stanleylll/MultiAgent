from app.agents.router import route_question
from app.agents.memory_agent import memory_recall, memory_write
from app.agents.retriever import kb_retrieve
from app.agents.synthesizer import synthesize_answer
from app.agents.script_agent import make_tcl_snippet
from app.agents.risk_agent import risk_check

import os
import json
import datetime
import hashlib
from app.agents.archive_agent import archive_agent
from app.agents.evaluator_agent import evaluator_agent
from app.agents.profile_agent import profile_agent
import glob



LOG_RETENTION_LIMIT = 5


def log_execution(step_name, data, logs):
    """Adds a step to the log collection."""
    logs.append({
        "step": step_name,
        "timestamp": datetime.datetime.now().isoformat(),
        "data": data
    })

def save_log_file(project_id, question, logs):
    """Writes the accumulated logs to a markdown file, archiving the old one if it exists."""
    # Use MD5 hash of the question to ensure one file per unique question
    q_hash = hashlib.md5(question.encode("utf-8")).hexdigest()
    filename = f"logs/trace_{q_hash}.md"
    
    # If file exists, archive the old content before overwriting
    if os.path.exists(filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                old_content = f.read()
            print(f"[Orchestrator] Archiving existing trace for question hash: {q_hash}")
            archive_agent.archive_trace(question, old_content)
        except Exception as e:
            print(f"[Orchestrator] Failed to archive existing trace: {e}")

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"# Agent Execution Log\n\n")
        f.write(f"**Timestamp:** {timestamp}\n")
        f.write(f"**Project ID:** `{project_id}`\n")
        f.write(f"**Question:** {question}\n\n")
        
        for entry in logs:
            f.write(f"## Step: {entry['step']}\n")
            f.write(f"```json\n")
            # Handle non-serializable objects (like Document) gracefully if needed
            try:
                f.write(json.dumps(entry['data'], indent=2, default=str))
            except:
                f.write(str(entry['data']))
            f.write(f"\n```\n\n")
            
    print(f"Log saved to {filename}")
    cleanup_old_logs()

def cleanup_old_logs():
    """Maintains only LOG_RETENTION_LIMIT most recent trace files."""
    # Find all trace files
    trace_files = glob.glob("logs/trace_*.md")
    
    # Sort files by modification time (newest first)
    trace_files.sort(key=os.path.getmtime, reverse=True)
    
    # Check if we have more than the limit
    if len(trace_files) > LOG_RETENTION_LIMIT:
        files_to_remove = trace_files[LOG_RETENTION_LIMIT:]
        print(f"[Orchestrator] Cleaning up {len(files_to_remove)} old trace files...")
        
        for file_path in files_to_remove:
            try:
                # 1. Read content to extract question (for archiving)
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                
                # Extract question safely
                question = "Unknown Question"
                for line in content.splitlines():
                    if line.startswith("**Question:**"):
                        question = line.replace("**Question:**", "").strip()
                        break
                
                # 2. Archive
                print(f"  Archiving and deleting: {file_path}")
                archive_agent.archive_trace(question, content)
                
                # 3. Delete
                os.remove(file_path)
            except Exception as e:
                print(f"  Failed to cleanup {file_path}: {e}")


def run_pipeline(question: str, project_id: str = "default"):
    execution_logs = []
    
    # 0) Check for archived traces (Reference)
    print("--- [Orchestrator] Step 0: Check Archives ---")
    archived_traces = archive_agent.retrieve_traces(question, top_k=1)
    if archived_traces:
        print(f"    Found {len(archived_traces)} archived trace(s) for reference.")
        # Log the suggestion/reference from archive (just metadata to avoid clutter)
        log_execution("Archive Retrieval", {
            "found": True, 
            "top_match_score": archived_traces[0]['score'],
            "archived_at": archived_traces[0]['archived_at']
        }, execution_logs)
    else:
        print("    No relevant archived traces found.")
        log_execution("Archive Retrieval", {"found": False}, execution_logs)
    
    # 1) Memory recall
    print("--- [Orchestrator] Step 1: Memory Recall ---")
    mem_hits = memory_recall(question, project_id, top_k=3)
    log_execution("Memory Recall", {"hits_count": len(mem_hits), "hits": mem_hits}, execution_logs)
    
    if mem_hits:
        print(f"    Found {len(mem_hits)} similar past questions.")

    # 2) Router
    print("--- [Orchestrator] Step 2: Routing ---")
    route = route_question(question, mem_hits)
    log_execution("Router", route, execution_logs)
    print(f"    Category: {route.get('category')}, Risk: {route.get('risk_level')}")

    # 3) KB retrieve (dcug.pdf)
    print("--- [Orchestrator] Step 3: KB Retrieval ---")
    # Use search query from router if available, else original question
    q_search = route.get("search_query", question)
    kb_hits = kb_retrieve(q_search, top_k=6)
    
    # Extract serializable part of KB hits for logging
    kb_log_data = []
    for d in kb_hits:
        # search_vectors returns a list of dicts with 'text' key
        content_snippet = d.get("text", "")[:300] + "..."
        kb_log_data.append({"content": content_snippet, "metadata": d.get("metadata", {})})
        
    log_execution("KB Retrieval", {"query": q_search, "hits": kb_log_data}, execution_logs)
    print(f"    Retrieved {len(kb_hits)} chunks.")

    # 4) Synthesize grounded answer
    print("--- [Orchestrator] Step 4: Synthesis ---")
    answer = synthesize_answer(question, route, mem_hits, kb_hits)
    log_execution("Synthesizer", {"answer": answer}, execution_logs)

    # 5) Generate runnable Tcl
    print("--- [Orchestrator] Step 5: Tcl Generation ---")
    tcl = make_tcl_snippet(question, route, kb_hits, answer)
    log_execution("Script Agent", {"tcl": tcl}, execution_logs)

    # 6) Risk/guardrails
    print("--- [Orchestrator] Step 6: Risk Check ---")
    checked = risk_check(question, route, kb_hits, answer, tcl)
    log_execution("Risk Agent", checked, execution_logs)
    
    final_output = {
        "question": question,
        "answer": answer,
        "tcl_script": tcl,
        "risk_assessment": checked,
        "sources": [h["chunk_id"] for h in kb_hits]
    }

    # 7) Write memory (store final)
    print("--- [Orchestrator] Step 7: Memory Write ---")
    memory_write(question, final_output, project_id)
    
    # 8) Evaluation
    print("--- [Orchestrator] Step 8: Evaluation ---")
    evaluation = evaluator_agent.evaluate_run(question, execution_logs)
    print(json.dumps(evaluation, indent=2))
    log_execution("Evaluator", evaluation, execution_logs)
    
    final_output["evaluation"] = evaluation

    # 9) User Profiling (Async-like update to KB)
    print("--- [Orchestrator] Step 9: User Profiling ---")
    profile_data = profile_agent.analyze_and_store(question, final_output)
    if profile_data:
        print(f"    Interest: {profile_data.get('user_interest')}")
        print(f"    Predictions: {', '.join(profile_data.get('predicted_questions', []))}")
    log_execution("Profile Agent", profile_data, execution_logs)
    final_output["profile_analysis"] = profile_data

    # 10) Save execution log
    save_log_file(project_id, question, execution_logs)

    return final_output
