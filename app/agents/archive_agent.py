import sqlite3
import json
import hashlib
import numpy as np
from app.llm_client import embed

DB_PATH = "data/trace_archive.sqlite"

class ArchiveAgent:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS trace_archive (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_hash TEXT,
                question TEXT,
                content TEXT,
                embedding BLOB,
                archived_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()

    def archive_trace(self, question: str, content: str):
        """Archives a trace content."""
        q_hash = hashlib.md5(question.encode("utf-8")).hexdigest()
        qv = embed(question)
        emb_bytes = np.array(qv, dtype=np.float32).tobytes()
        
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO trace_archive (question_hash, question, content, embedding) VALUES (?, ?, ?, ?)",
            (q_hash, question, content, emb_bytes)
        )
        conn.commit()
        conn.close()
        print(f"[ArchiveAgent] Archived trace for question hash: {q_hash}")

    def retrieve_traces(self, question: str, top_k: int = 1):
        """Retrieves similar archived traces to serve as reference."""
        qv = embed(question)
        q_vec = np.array(qv, dtype=np.float32)
        norm_q = np.linalg.norm(q_vec)

        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        # Fetch all traces. For larger scale, use a proper vector DB or FAISS.
        cur.execute("SELECT question, content, embedding, archived_at FROM trace_archive")
        rows = cur.fetchall()
        
        if not rows:
            conn.close()
            return []

        hits = []
        for q_text, content, emb_blob, archived_at in rows:
            vec = np.frombuffer(emb_blob, dtype=np.float32)
            norm_v = np.linalg.norm(vec)
            
            if norm_q == 0 or norm_v == 0:
                score = 0
            else:
                score = np.dot(q_vec, vec) / (norm_q * norm_v)
            
            hits.append({
                "question": q_text,
                "content": content,
                "archived_at": archived_at,
                "score": float(score)
            })
            
        conn.close()
        
        # Sort by score descending
        hits.sort(key=lambda x: x["score"], reverse=True)
        return hits[:top_k]

# Global instance for easy import
archive_agent = ArchiveAgent()
