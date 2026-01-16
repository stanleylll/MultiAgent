from app.llm_client import get_llm
from app.kb.vector_store import add_documents
from langchain_core.documents import Document
import json

class ProfileAgent:
    def __init__(self):
        self.llm = get_llm()

    def analyze_and_store(self, question: str, answer_data: dict):
        """
        Analyzes the interaction to extract user interest and predicted questions,
        then stores them in the Knowledge Base.
        """
        answer_text = answer_data.get("answer", "")
        
        prompt = f"""
        You are a User Profiling Expert for an EDA Tool Assistant.
        Analyze the following Question and Answer interaction.
        
        Question: "{question}"
        Answer: "{answer_text[:500]}..." (truncated for brevity)
        
        Task:
        1. Identify the user's likely technical interest or goal (e.g., "Optimizing for Area", "Learning Tcl Syntax").
        2. Predict 3 likely follow-up questions the user might ask next.
        
        Return a JSON object with this structure:
        {{
            "user_interest": "<short description>",
            "predicted_questions": ["<Q1>", "<Q2>", "<Q3>"]
        }}
        """
        
        try:
            response = self.llm.invoke(prompt)
            content = response.content.strip()
            # specific cleanup for json
            if content.startswith("```json"):
                content = content.replace("```json", "").replace("```", "")
            
            result = json.loads(content)
            
            user_interest = result.get("user_interest", "General EDA")
            predicted_qs = result.get("predicted_questions", [])
            
            # Create Documents to add to KB
            new_docs = []
            
            # Doc 1: User Interest Profile (Low weight validation, high semantic value for similar future topics)
            # We prefix with "User Profile:" so it stands out but is retrievable by semantic search
            profile_text = f"User Profile Insight: User is interested in {user_interest}. Context: {question}"
            new_docs.append(Document(
                page_content=profile_text,
                metadata={"type": "user_profile", "source": "ProfileAgent", "related_q": question}
            ))
            
            # Doc 2-4: Predicted Questions as "Suggested Context"
            # If user asks Q1 next, RAG might retrieve this 'prediction' which could point back to this context?
            # Actually, standard RAG retrieves *answers*. 
            # Storing the predicted questions helps if we match the *user's next question* against *this stored question*.
            # But the content should be helpful. 
            # Let's store the predicted questions as "Potential Next Steps" linked to the current topic.
            for i, pq in enumerate(predicted_qs):
                pred_text = f"Predicted Follow-up: {pq}. Context: Related to {user_interest} and previous question '{question}'."
                new_docs.append(Document(
                    page_content=pred_text,
                    metadata={"type": "predicted_question", "source": "ProfileAgent", "related_q": question}
                ))
            
            # Update KB
            success = add_documents(new_docs)
            if success:
                print(f"[ProfileAgent] Stored interest '{user_interest}' and {len(predicted_qs)} predictions to KB.")
                return result
            else:
                print(f"[ProfileAgent] Failed to update KB.")
                return None
                
        except Exception as e:
            print(f"[ProfileAgent] Error during analysis: {e}")
            return None

profile_agent = ProfileAgent()
