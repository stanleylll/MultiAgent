# EDA Multi-Agent System Instruction Guide

This project is a multi-agent AI system for answering Synopsys Design Compiler (DC) questions using RAG (Retrieval Augmented Generation) on the `dcug.pdf` user guide.

## Directory Structure
- `app/agents/`: Individual agent logic (Router, Retriever, etc.)
- `app/kb/`: vector store and ingestion scripts
- `app/storage/`: SQLite memory
- `data/`: Place your `dcug.pdf` here and where the vector index lives.

## Prerequisites
- Docker & Docker Compose OR Python 3.10+
- OpenAI API Key

## Setup & Running

### Option A: Using Docker (Recommended)

1.  **Prepare Data**:
    Put your `dcug.pdf` into `eda-multiagent/data/dcug.pdf`.

2.  **Environment Variables**:
    Create a `.env` file in `eda-multiagent/` with your key:
    ```
    OPENAI_API_KEY=sk-...
    ```

3.  **Build and Run**:
    ```bash
    cd eda-multiagent
    docker-compose up --build -d
    ```
    The API will be available at `http://localhost:8000`.

4.  **Ingest Knowledge Base (First Time Only)**:
    You need to create the vector index inside the container:
    ```bash
    docker exec -it eda-agent python app/kb/ingest_dcug.py --pdf data/dcug.pdf
    ```
    *Note: This might take a few minutes depending on PDF size.*

### Option B: Local Python Run

1.  **Install**:
    ```bash
    cd eda-multiagent
    # On Windows (Standard):
    py -m venv .venv
    # Or if 'py' is not available:
    # python -m venv .venv
    
    # Activate:
    # 1. Command Prompt / PowerShell:
    .venv\Scripts\activate
    
    # 2. Git Bash (Windows):
    source .venv/Scripts/activate
    
    # 3. Mac/Linux:
    # source .venv/bin/activate
    
    pip install -r requirements.txt
    ```

2.  **Set Key**:
    ```bash
    set OPENAI_API_KEY=sk-...
    ```

3.  **Ingest**:
    ```bash
    python app/kb/ingest_dcug.py --pdf data/dcug.pdf
    ```

4.  **Run Server**:
    ```bash
    uvicorn app.main:app --reload
    ```

## Usage

Send a POST request to `/ask`:

```bash
curl -X POST "http://localhost:8000/ask" ^
     -H "Content-Type: application/json" ^
     -d "{\"question\": \"How do I set a false path?\"}"
```

Response will contain:
-   `answer`: Grounded explanation.
-   `tcl_script`: Executable code.
-   `risk_assessment`: Safety warnings.
