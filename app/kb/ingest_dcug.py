import argparse
import os
import sys

# Add project root to sys.path to allow running script directly
sys.path.append(os.getcwd())

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.kb.vector_store import create_vector_store

def ingest_pdf(pdf_path: str, index_output_dir: str):
    """Reads PDF, chunks it, and builds FAISS index."""
    if not os.path.exists(pdf_path):
        print(f"Error: File not found: {pdf_path}")
        return

    print("Loading PDF...")
    loader = PyPDFLoader(pdf_path)
    # Load and split by pages first, or use the loader's split
    raw_docs = loader.load()
    print(f"Loaded {len(raw_docs)} pages.")

    # Splitter strategy
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100,
        length_function=len,
        add_start_index=True,
    )
    
    print("Chunking documents...")
    docs = text_splitter.split_documents(raw_docs)
    print(f"Created {len(docs)} chunks.")

    # Add metadata for retrieval display
    for i, doc in enumerate(docs):
        doc.metadata["chunk_id"] = i
        # Ensure 'source' and 'page' are present (PyPDFLoader adds them)
        
    print("Creating vector store (this may take a while)...")
    create_vector_store(docs)
    print(f"Index saved to {index_output_dir}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True, help="Path to PDF file")
    parser.add_argument("--out", default="data/index", help="Output directory for index")
    args = parser.parse_args()
    
    ingest_pdf(args.pdf, args.out)
