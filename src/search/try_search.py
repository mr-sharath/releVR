import argparse, os, numpy as np
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from .retrieve import search_by_embedding
from src.compat.rules import infer_category_from_query

def main():
    load_dotenv()
    parser = argparse.ArgumentParser()
    parser.add_argument("query", type=str)
    parser.add_argument("--device", type=str, default=None)
    parser.add_argument("--max_price", type=float, default=None)
    parser.add_argument("--k", type=int, default=10)
    args = parser.parse_args()

    cat_hint = infer_category_from_query(args.query)
    model_name = os.getenv("EMBED_MODEL_NAME", "BAAI/bge-small-en-v1.5")
    enc = SentenceTransformer(model_name, trust_remote_code=True); enc.max_seq_length = 256
    qvec = enc.encode([args.query], normalize_embeddings=True, convert_to_numpy=True)[0].astype(np.float32)

    rows = search_by_embedding(qvec, args.query, k=args.k, device=args.device, max_price=args.max_price, category_hint=cat_hint)

    print(f"\nQuery: {args.query} | device={args.device} | max_price={args.max_price} | k={args.k} | cat_hint={cat_hint}\n")
    for i,(sku,title,brand,category,price,image_url,compat,cosine_score,cat_match,text_rank) in enumerate(rows,1):
        whys = []
        if args.device and args.device in (compat or []): whys.append(f"fits {args.device}")
        if args.max_price and price <= args.max_price: whys.append(f"<= ${args.max_price:.0f}")
        if cat_hint and category == cat_hint: whys.append(f"category: {cat_hint}")
        if text_rank and text_rank > 0: whys.append(f"text match")
        print(f"{i:>2}. {title}  (${price:.2f})  [{brand} · {category}]  cos={cosine_score:.3f}  tr={text_rank:.3f}")
        if whys: print("    why:", "; ".join(whys))
    print()

if __name__ == "__main__":
    main()
