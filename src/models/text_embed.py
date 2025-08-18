import os, numpy as np
from dotenv import load_dotenv
from psycopg import connect
from pgvector.psycopg import register_vector           # <-- keep only this
from sentence_transformers import SentenceTransformer

load_dotenv()
DATABASE_URL = os.environ["DATABASE_URL"]
MODEL_NAME   = os.getenv("EMBED_MODEL_NAME", "BAAI/bge-small-en-v1.5")

def main():
    model = SentenceTransformer(MODEL_NAME, trust_remote_code=True)
    model.max_seq_length = 512

    with connect(DATABASE_URL) as conn, conn.cursor() as cur:
        # Enable pgvector adaptation on this connection
        register_vector(conn)

        cur.execute("SELECT id, title, coalesce(description,'') FROM products ORDER BY created_at")
        rows = cur.fetchall()
        texts = [(t + " " + d).strip() for (_, t, d) in rows]

        embs = model.encode(
            texts,
            normalize_embeddings=True,
            convert_to_numpy=True,
            batch_size=64,
            show_progress_bar=True
        )

        for (pid, _, _), e in zip(rows, embs):
            vec = e.astype(np.float32).tolist()       # <-- pass a Python list
            cur.execute("""
                INSERT INTO embeddings_text (product_id, embedding, model)
                VALUES (%s, %s, %s)
                ON CONFLICT (product_id, model)
                DO UPDATE SET embedding = EXCLUDED.embedding
            """, (pid, vec, MODEL_NAME))

        conn.commit()
        print(f"Embedded {len(rows)} products.")

if __name__ == "__main__":
    main()
