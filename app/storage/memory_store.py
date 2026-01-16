import sqlite3
import json
import numpy as np

# Simple connection handling
DB_PATH = "data/memory.sqlite"

class MemoryStore:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        # Create table if not exists
        # We store embedding as a blob (bytes) or JSON string
        # For simple similarity in SQLite without extensions, we might just scan.
        # But this code mentioned "Memory Agent" does similarity search.
        # Since we use FAISS for the KB, we *could* use FAISS for memory too, or just simple cosine scan here since memory is likely small.
        # Let's simple cosine scan in python for now (assuming memory < 1000 items).
        cur.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT,
                question TEXT,
                embedding BLOB,
                payload TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()

    def insert(self, project_id: str, question: str, embedding: list[float], payload: dict):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        # Convert embedding to bytes
        emb_bytes = np.array(embedding, dtype=np.float32).tobytes()
        payload_json = json.dumps(payload)
        
        cur.execute(
            "INSERT INTO history (project_id, question, embedding, payload) VALUES (?, ?, ?, ?)",
            (project_id, question, emb_bytes, payload_json)
        )
        conn.commit()
        conn.close()

    def similarity_search(self, project_id: str, query_embedding: list[float], top_k: int = 3):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        
        cur.execute("SELECT question, embedding, payload, created_at FROM history WHERE project_id = ?", (project_id,))
        rows = cur.fetchall()
        
        if not rows:
            conn.close()
            return []

        # Brute-force cosine similarity (NumPy)
        q_vec = np.array(query_embedding, dtype=np.float32)
        norm_q = np.linalg.norm(q_vec)
        
        hits = []
        for q_text, emb_blob, payload_json, created_at in rows:
            vec = np.frombuffer(emb_blob, dtype=np.float32)
            norm_v = np.linalg.norm(vec)
            
            if norm_q == 0 or norm_v == 0:
                score = 0
            else:
                score = np.dot(q_vec, vec) / (norm_q * norm_v)
            
            hits.append({
                "question": q_text,
                "answer": json.loads(payload_json), # Assuming payload contains the answer or is the full record
                "created_at": created_at,
                "score": float(score)
            })
            
        conn.close()
        
        # Sort by score descending
        hits.sort(key=lambda x: x["score"], reverse=True)
        return hits[:top_k]

    def get_recent_history(self, project_id: str, limit: int = 10):
        """Retrieves the most recent Q&A pairs for a project."""
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        
        cur.execute("""
            SELECT question, payload, created_at 
            FROM history 
            WHERE project_id = ? 
            ORDER BY created_at DESC 
            LIMIT ?
        """, (project_id, limit))
        
        rows = cur.fetchall()
        conn.close()
        
        history = []
        for q, payload_json, created_at in rows:
            try:
                payload = json.loads(payload_json)
                history.append({
                    "question": q,
                    "answer": payload.get("answer", ""),
                    "created_at": created_at
                })
            except:
                continue
                
        return history
