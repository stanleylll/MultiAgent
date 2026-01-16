import os
import faiss
import pickle
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from app.llm_client import get_embeddings

INDEX_PATH = "data/index"

def get_vector_store():
    """Loads the FAISS index from disk or returns None if not found."""
    embeddings = get_embeddings()
    if os.path.exists(INDEX_PATH):
        try:
            return FAISS.load_local(INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
        except Exception as e:
            print(f"Error loading index: {e}")
            return None
    return None

def create_vector_store(documents: list[Document]):
    """Creates a new FAISS index from documents and saves it."""
    embeddings = get_embeddings()
    vector_store = FAISS.from_documents(documents, embeddings)
    vector_store.save_local(INDEX_PATH)
    return vector_store

def search_vectors(query: str, top_k: int = 5):
    """Searches the vector store."""
    vector_store = get_vector_store()
    if not vector_store:
        return []
    
    # search_type="similarity" is default
    results = vector_store.similarity_search_with_score(query, k=top_k)
    
    hits = []
    for doc, score in results:
        hits.append({
            "chunk_id": doc.metadata.get("chunk_id"),
            "text": doc.page_content,
            "page_range": doc.metadata.get("page", "?"),
            "section_title": doc.metadata.get("source", "Unknown"), # Using source as proxy for title/filename
            "score": float(score)
        })
    return hits

def add_documents(documents: list[Document]):
    """Adds new documents to the existing vector store."""
    vector_store = get_vector_store()
    if vector_store:
        vector_store.add_documents(documents)
        vector_store.save_local(INDEX_PATH)
        return True
    else:
        # If no index exists, create one
        create_vector_store(documents)
        return True

