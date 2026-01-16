from app.llm_client import chat

def risk_check(question: str, route: dict, kb_hits: list, answer: str, tcl: str) -> dict:
    """Analyzes the proposed answer and script for potential risks."""
    
    prompt = f"""
You are the Safety Guardrail for an EDA system.
Review the following Tcl script and advice for dangerous operations (e.g., set_false_path without justification, deleting files, skipping signoff).

Question: {question}
Proposed Answer: {answer}
Proposed Tcl:
{tcl}

If SAFE, return: {{ "status": "PASS", "comments": "..." }}
If RISKY, return: {{ "status": "WARN", "comments": "Explain the risk..." }}
"""
    response = chat(prompt)
    
    # Naive parsing
    if "status" not in response:
        # Just return the raw test as comment if not proper JSON
        return {"status": "UNKNOWN", "comments": response}
    
    # Try to parse strict JSON if possible, or just look for keywords
    import json
    try:
        cleaned = response.replace("```json", "").replace("```", "").strip()
        return json.loads(cleaned)
    except:
        return {"status": "UNKNOWN", "comments": response}
