from app.kb.vector_store import search_vectors
from app.agents.rerank_agent import rerank_agent

def kb_retrieve(query: str, top_k: int = 5):
    """Retrieves and reranks relevant chunks from the Knowledge Base."""
    # 1. Initial retrieval - get more candidates for reranking
    initial_hits = search_vectors(query, top_k=top_k * 3)
    
    # 2. Rerank using LLM judgment
    final_hits = rerank_agent.rerank_hits(query, initial_hits, top_k=top_k)
    
    return final_hits
