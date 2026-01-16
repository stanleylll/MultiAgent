from app.llm_client import chat

def make_tcl_snippet(question: str, route: dict, kb_hits: list, answer: str) -> str:
    """Generates a runnable Tcl snippet based on the answer and KB."""
    
    # Extract raw text from top hit for strong grounding
    kb0 = kb_hits[0]["text"] if kb_hits else ""
    
    prompt = f"""
Based on the grounded answer, produce a minimal runnable Synopsys Design Compiler (dc_shell) Tcl snippet.
The snippet should address the user's specific request.
Include comments explaining what each command does.
Do NOT invent commands not supported by the KB.

Q: {question}
Answer: {answer}
Primary KB Reference: {kb0}

Output strictly the Tcl code block wrapped in ```tcl ... ```.
"""
    response = chat(prompt)
    
    # Extract code block
    if "```tcl" in response:
        return response.split("```tcl")[1].split("```")[0].strip()
    elif "```" in response:
        return response.split("```")[1].split("```")[0].strip()
    
    return response.strip()
