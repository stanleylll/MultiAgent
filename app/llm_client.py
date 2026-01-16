import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from langchain_openai import ChatOpenAI
from langchain_openai import OpenAIEmbeddings

def get_llm():
    """Returns a configured LLM client."""
    # Ensure OPENAI_API_KEY is set in environment variables
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        # Fallback for dev/testing if needed, or raise error
        print("Warning: OPENAI_API_KEY not set.")
    
    return ChatOpenAI(
        model="gpt-4o", # Or gpt-3.5-turbo as fallback
        temperature=0.0, # Low temp for factual answers
        openai_api_key=api_key
    )

def get_embeddings():
    """Returns a configured Embeddings client."""
    api_key = os.getenv("OPENAI_API_KEY")
    return OpenAIEmbeddings(openai_api_key=api_key)

def chat(prompt: str) -> str:
    """Simple wrapper for one-off chat completions."""
    llm = get_llm()
    response = llm.invoke(prompt)
    return response.content

def embed(text: str) -> list[float]:
    """Wrapper for one-off embedding."""
    embeddings = get_embeddings()
    return embeddings.embed_query(text)
