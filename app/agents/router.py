import json
from app.llm_client import chat

def route_question(question: str, mem_hits: list[dict]) -> dict:
    """Decides the category and search keywords for the question."""
    
    context_summary = ""
    if mem_hits:
        context_summary = f"(Possibly relevant past Q: {mem_hits[0]['question']})"
            
    prompt = f"""
You are a Router Agent for an EDA support system.
Classify the user's question into one of: 'Synthesis', 'Constraints', 'Timing', 'Libraries', 'Troubleshooting', 'Other'.
Also provide a 'search_query' optimized for vector search in a Synopsys Design Compiler user guide.
Assess 'risk_level' (Low/Medium/High) based on if the user is changing design behavior or just asking for info.

Question: {question} {context_summary}

Return JSON ONLY:
{{
  "category": "...",
  "search_query": "...",
  "risk_level": "..."
}}
"""
    response = chat(prompt)
    try:
        # Clean up code blocks if LLM returns ```json ... ```
        cleaned = response.replace("```json", "").replace("```", "").strip()
        return json.loads(cleaned)
    except Exception as e:
        print(f"Router error: {e}")
        # Fallback
        return {"category": "Other", "search_query": question, "risk_level": "Low"}
