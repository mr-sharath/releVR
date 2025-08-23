from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List

from service.deps import embed_query
from src.search.retrieve import search_by_embedding
from src.compat.rules import infer_category_from_query

from dotenv import load_dotenv
load_dotenv()

app = FastAPI(title="releVR API", version="0.1")

from src.compat.rules import normalize_device

# ...
device = normalize_device(device)

# CORS for later (Vercel UI)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten later
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)

class Hit(BaseModel):
    sku: str
    title: str
    brand: str
    category: str
    price: float
    image_url: str
    score: float
    why: str

class SearchResponse(BaseModel):
    query: str
    device: Optional[str] = None
    max_price: Optional[float] = None
    category_hint: Optional[str] = None
    hits: List[Hit]

@app.get("/")
def root():
    return {
        "ok": True,
        "message": "releVR API",
        "try": ["/healthz", "/search?q=head%20strap%20for%20quest%203&device=Meta%20Quest%203&max_price=60&k=5", "/docs"]
    }

@app.get("/healthz")
def healthz():
    return {"ok": True}

@app.get("/search", response_model=SearchResponse)
def search(
    q: str = Query(..., min_length=2),
    device: Optional[str] = None,
    max_price: Optional[float] = None,
    k: int = 20
):
    # 1) small rule: infer category intent from query text
    cat_hint = infer_category_from_query(q)

    # 2) embed query
    qvec = embed_query(q)

    # 3) retrieve with hybrid ranking (cat + text + vectors)
    rows = search_by_embedding(
        qvec=qvec,
        query_text=q,
        k=k,
        device=device,
        max_price=max_price,
        category_hint=cat_hint
    )

    # 4) shape output + human "why"
    hits = []
    for (sku, title, brand, category, price, image_url,
         compatible_with, cosine_score, cat_match, text_rank) in rows:

        whys = []
        if device and device in (compatible_with or []):
            whys.append(f"fits {device}")
        if max_price is not None and price <= max_price:
            whys.append(f"<= ${max_price:.0f}")
        if cat_hint and category == cat_hint:
            whys.append(f"category: {cat_hint}")
        if text_rank and text_rank > 0:
            whys.append("text match")

        hits.append(Hit(
            sku=sku,
            title=title,
            brand=brand,
            category=category,
            price=float(price),
            image_url=image_url,
            score=float(cosine_score),
            why="; ".join(whys) if whys else "semantic match"
        ))

    return SearchResponse(
        query=q, device=device, max_price=max_price,
        category_hint=cat_hint, hits=hits
    )
