from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.orchestrator import run_pipeline
from app.agents.memory_agent import analyze_user_profile
import os

app = FastAPI(title="EDA Multi-Agent System")

class QueryRequest(BaseModel):
    question: str
    project_id: str = "default"

class QueryResponse(BaseModel):
    question: str
    answer: str
    tcl_script: str
    risk_assessment: dict
    sources: list
    evaluation: dict = None
    profile_analysis: dict = None

@app.get("/")
def read_root():
    return {"status": "EDA Multi-Agent System Ready"}

@app.post("/ask", response_model=QueryResponse)
def ask_question(request: QueryRequest):
    try:
        # Check if index exists, warn if not
        if not os.path.exists("data/index"):
            # This check is just for helpful error msg
            pass
            
        result = run_pipeline(request.question, request.project_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analyze_user")
def analyze_user(project_id: str = "default"):
    """Analyzes the user's question history to provide a profile summary."""
    try:
        analysis = analyze_user_profile(project_id)
        return {"project_id": project_id, "analysis": analysis}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
