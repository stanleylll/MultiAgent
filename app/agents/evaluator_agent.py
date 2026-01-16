from app.llm_client import get_llm
import json

class EvaluatorAgent:
    def __init__(self):
        self.llm = get_llm()

    def evaluate_run(self, question: str, logs: list) -> dict:
        """
        Analyzes the execution logs and grades each agent based on the benchmark.
        """
        # Extract relevant outputs from logs
        context = self._extract_context(logs)
        
        prompt = f"""
        You are an expert EDA Tool QA System Evaluator. 
        Your job is to grade the performance of each agent in the pipeline based on the provided execution context.
        
        User Question: "{question}"
        
        Evaluation Criteria (1-5 Scale):
        - 5: Excellent (Perfect)
        - 4: Good (Minor issues)
        - 3: Fair (Partial/Format issues)
        - 2: Poor (Hallucinations/Irrelevant)
        - 1: Bad (Wrong/Dangerous)

        Execution Context:
        {json.dumps(context, indent=2)}

        Task:
        Evaluate the following agents if their data is present:
        1. Memory Agent (Did it retrieve relevant past Q&A?)
        2. Router Agent (Did it classify correctly and generate a good search query?)
        3. Retriever (Did the chunks contain the answer?)
        4. Synthesizer (Is the answer grounded and helpful?)
        5. Script Agent (Is the Tcl script valid and correct?)
        6. Risk Agent (Did it correctly flag safety issues?)

        Return a JSON object with the following structure:
        {{
            "scores": {{
                "Memory Agent": {{ "score": <int>, "reason": "<string>" }},
                "Router Agent": {{ "score": <int>, "reason": "<string>" }},
                "Retriever": {{ "score": <int>, "reason": "<string>" }},
                "Synthesizer": {{ "score": <int>, "reason": "<string>" }},
                "Script Agent": {{ "score": <int>, "reason": "<string>" }},
                "Risk Agent": {{ "score": <int>, "reason": "<string>" }}
            }},
            "overall_score": <float>,
            "summary": "<string>"
        }}
        """
        
        try:
            response = self.llm.invoke(prompt)
            content = response.content.strip()
            # Clean up potential markdown formatting
            if content.startswith("```json"):
                content = content.replace("```json", "").replace("```", "")
            
            result = json.loads(content)
            return result
        except Exception as e:
            print(f"[Evaluator] Error evaluating run: {e}")
            return {"error": str(e)}

    def _extract_context(self, logs: list) -> dict:
        """Helper to structure log data for the LLM."""
        context = {}
        for entry in logs:
            step = entry.get("step")
            data = entry.get("data")
            
            if step == "Memory Recall":
                context["Memory Agent"] = data
            elif step == "Router":
                context["Router Agent"] = data
            elif step == "KB Retrieval":
                # Summarize hits to avoid token limits
                hits_summary = []
                if data and "hits" in data:
                    for h in data["hits"]:
                        # orchestrator now uses 'content' key in the dict
                        hits_summary.append(h.get("content", "")[:500] + "...")
                context["Retriever"] = {"query": data.get("query"), "hits_preview": hits_summary}
            elif step == "Synthesizer":
                context["Synthesizer"] = data
            elif step == "Script Agent":
                context["Script Agent"] = data
            elif step == "Risk Agent":
                context["Risk Agent"] = data
                
        return context

evaluator_agent = EvaluatorAgent()
