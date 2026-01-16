from app.llm_client import get_llm
import json

class RerankAgent:
    def __init__(self):
        self.llm = get_llm()

    def rerank_hits(self, query: str, hits: list, top_k: int = 5) -> list:
        """
        Uses the LLM to rerank retrieved hits based on relevance to the query.
        """
        if not hits:
            return []
            
        # Format hits for the LLM
        hits_to_judge = []
        for i, h in enumerate(hits):
            hits_to_judge.append({
                "index": i,
                "content": h.get("text", "")[:800] # Provide enough context for judgment
            })
            
        prompt = f"""
        You are an expert EDA retrieval quality assistant. 
        Your task is to rerank a set of retrieved document chunks based on their relevance to the user's question.
        
        User Question: "{query}"
        
        Retrieve Chunks:
        {json.dumps(hits_to_judge, indent=2)}
        
        Instructions:
        1. Analyze each chunk's relevance to the question.
        2. Identify chunks that are irrelevant or contains hallucinated information.
        3. Return a list of indices of the most relevant chunks, in order of importance.
        4. Focus on chunks that provide exact commands or direct answers.
        
        Return a JSON object with this structure:
        {{
            "ranked_indices": [<int>, <int>, ...]
        }}
        """
        
        try:
            response = self.llm.invoke(prompt)
            content = response.content.strip()
            # specific cleanup for json
            if content.startswith("```json"):
                content = content.replace("```json", "").replace("```", "")
            
            result = json.loads(content)
            ranked_indices = result.get("ranked_indices", [])
            
            # Map indices back to original hit objects
            reranked_hits = []
            seen_indices = set()
            for idx in ranked_indices:
                if 0 <= idx < len(hits) and idx not in seen_indices:
                    reranked_hits.append(hits[idx])
                    seen_indices.add(idx)
                    
            # Limit to top_k
            return reranked_hits[:top_k]
            
        except Exception as e:
            print(f"[RerankAgent] Error during reranking: {e}")
            # Fallback to original hits if reranking fails
            return hits[:top_k]

rerank_agent = RerankAgent()
