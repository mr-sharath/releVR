import os
import numpy as np
from psycopg import connect
from pgvector.psycopg import register_vector
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.environ["DATABASE_URL"]
MODEL_NAME   = os.getenv("EMBED_MODEL_NAME", "BAAI/bge-small-en-v1.5")

def search_by_embedding(
    qvec: np.ndarray,
    query_text: str,
    k: int = 20,
    device: str | None = None,
    max_price: float | None = None,
    category_hint: str | None = None,
):
    qvec_list = np.asarray(qvec, dtype=np.float32).reshape(-1).tolist()

    sql = """
    WITH ranked AS (
      SELECT
        p.sku, p.title, p.brand, p.category, p.price, p.image_url, p.compatible_with,
        1 - (e.embedding <=> %s::vector) AS cosine_score,
        CASE WHEN %s::text IS NOT NULL AND p.category = %s::text THEN 1 ELSE 0 END AS cat_match,
        ts_rank_cd(
          to_tsvector('simple', coalesce(p.title,'') || ' ' || coalesce(p.description,'')),
          plainto_tsquery('simple', %s)
        ) AS text_rank
      FROM embeddings_text e
      JOIN products p ON p.id = e.product_id
      WHERE e.model = %s
        AND (
          %s::text IS NULL OR EXISTS (
            SELECT 1 FROM unnest(p.compatible_with) x`
            WHERE lower(x) = lower(%s::text)
          )
        )

        AND (%s::numeric IS NULL OR p.price <= %s::numeric)
    )
    SELECT *
    FROM ranked
    ORDER BY cat_match DESC, text_rank DESC, (1 - cosine_score) ASC
    LIMIT %s;
    """
    params = (
        qvec_list, category_hint, category_hint, query_text,
        MODEL_NAME,
        device, device,
        max_price, max_price,
        k
    )

    with connect(DATABASE_URL) as conn, conn.cursor() as cur:
        register_vector(conn)
        cur.execute(sql, params)
        return cur.fetchall()
