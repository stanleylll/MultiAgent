from app.storage.memory_store import MemoryStore
from app.llm_client import embed

_store = MemoryStore("data/memory.sqlite")

def memory_recall(question: str, project_id: str, top_k: int = 3):
    """Retrieves similar past questions."""
    qv = embed(question)
    return _store.similarity_search(project_id, qv, top_k=top_k)

def memory_write(question: str, final_payload: dict, project_id: str):
    """Saves the current Q&A to history."""
    qv = embed(question)
    _store.insert(project_id, question, qv, final_payload)

def analyze_user_profile(project_id: str):
    """Analyzes recent history to determine user's interest areas."""
    from app.llm_client import get_llm
    
    # 1. Get recent history
    history = _store.get_recent_history(project_id, limit=20)
    if not history:
        return "No history available to analyze."

    # 2. Format for LLM
    history_text = "\n".join([f"Q: {h['question']}" for h in history])
    
    # 3. Prompt
    prompt = f"""
    Based on the following user questions regarding Synopsys Design Compiler, 
    analyze the user's primary areas of interest, technical level, and potential pain points.
    
    User Questions:
    {history_text}
    
    Provide a concise analysis (bullet points).
    """
    
    # 4. Call LLM
    llm = get_llm()
    response = llm.invoke(prompt)
    return response.content
