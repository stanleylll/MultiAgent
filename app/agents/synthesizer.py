from app.llm_client import chat

def synthesize_answer(question: str, route: dict, mem_hits: list, kb_hits: list) -> str:
    """Generates a grounded answer using retrieved contexts."""
    
    context_text = ""
    if kb_hits:
        context_text = "\n\n".join(
            [f"[{i}] (Page {h['page_range']}): {h['text']}" for i, h in enumerate(kb_hits)]
        )
    else:
        context_text = "No relevant documents found in KB."

    mem_text = ""
    if mem_hits:
        mem_text = f"Similar past question: {mem_hits[0].get('question')}\nPast Answer: {mem_hits[0].get('answer')}"

    prompt = f"""
    You are an expert Synopsys Design Compiler assistant.
    Your goal is to explain the "Why" and "How" of the solution based on the provided Context.
    
    IMPORTANT RULES:
    1. EXPLAIN concepts clearly.
    2. Cite sources using [0], [1] format.
    3. DO NOT OUTPUT Tcl SCRIPTS OR CODE BLOCKS (```tcl ...```). 
       - You may mention command names inline (e.g. `ungroup`), but DO NOT writing full multi-line scripts.
       - The user has a separate agent that handles script generation. duplication is bad.
    4. If the KB doesn't cover it, say "I don't know".
    5. **AGGRESSIVELY** use bolding (**text**) for:
       - ALL Command names (e.g. **compile_ultra**)
       - Key technical terms (e.g. **scan chains**, **setup time**)
       - Crucial configuration values or variables.
    6. Structure the answer with bullet points for readability.
    
    Question: {question}
    
    Context from KB (Sources):
    {context_text}
    
    Context from Memory:
    {mem_text}
    
    Answer:
    """
    return chat(prompt)
