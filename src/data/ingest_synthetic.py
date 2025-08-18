import os, random, uuid
from datetime import datetime
from psycopg import connect
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.environ["DATABASE_URL"]

DEVICES = ["Meta Quest 3", "PS VR2", "PICO 4", "DPVR E4"]
BRANDS  = ["BOBOVR", "KIWI Design", "Anker", "Sony", "Meta", "DPVR", "AMVR", "Orzero"]
CATS    = [
    "Headsets", "Head Straps", "Cases", "Charging Docks",
    "Cables", "Face Cushions", "3D Printer Accessories"
]

PRICE = {
    "Headsets": (299, 899),
    "Head Straps": (20, 85),
    "Cases": (18, 75),
    "Charging Docks": (40, 220),
    "Cables": (9, 49),
    "Face Cushions": (15, 60),
    "3D Printer Accessories": (6, 120),
}

DESCR = {
    "Head Straps": ["Elite", "Comfort", "Balanced", "Halo", "Pro"],
    "Cases": ["Hard Shell", "Travel", "Compact", "Shockproof", "Slim"],
    "Charging Docks": ["Fast Charge", "Dual", "Magnetic", "RGB", "Vertical"],
    "Cables": ["USB-C", "Link", "High-Speed", "Braided", "Right-Angle"],
    "Face Cushions": ["PU Leather", "Cooling", "Hygienic", "Memory Foam", "Sweat-proof"],
    "3D Printer Accessories": ["Nozzle Set", "Build Plate", "PLA Spool", "Enclosure", "Dry Box"],
    "Headsets": ["Bundle", "Refurb", "Standard", "Pro Kit", "Starter Kit"],
}

# ---- category → image keywords (very small, easy to tweak) ----
CATEGORY_KEYWORDS = {
    "Head Straps": "vr,headset,strap",
    "Cases": "vr,case,bag",
    "Charging Docks": "vr,charging,dock,base",
    "Cables": "usb-c,cable,wire",
    "3D Printer Accessories": "3d-printer,tool,filament",
}

def image_for(category: str, sku: str) -> str:
    """
    Returns a stable Unsplash URL based on category words.
    `sig` makes the image deterministic per SKU (so it doesn't change).
    """
    kw = CATEGORY_KEYWORDS.get(category, "vr,accessory")
    sig = abs(hash(sku)) % 10000
    return f"https://source.unsplash.com/640x480/?{kw}&sig={sig}"

def mk_sku(prefix="VR"): return f"{prefix}-{uuid.uuid4().hex[:8].upper()}"

def pick_price(cat: str) -> float:
    lo, hi = PRICE[cat]
    return round(random.uniform(lo, hi), 2)

def mk_title(brand: str, cat: str, device: str) -> str:
    if cat == "Headsets":
        tag = random.choice(DESCR["Headsets"])
        return f"{brand} {device} {tag} Headset"
    else:
        tag = random.choice(DESCR.get(cat, [""]))
        tag = f" {tag}" if tag else ""
        return f"{brand}{tag} {cat[:-1]} for {device}"

def mk_item(cat: str):
    device = random.choice(DEVICES)
    brand  = random.choice(BRANDS)
    sku    = mk_sku()  # generate first so we can make a stable image URL
    title  = mk_title(brand, cat, device)
    desc   = f"{title} – compatible with {device}. Premium build, lightweight."
    price  = pick_price(cat)
    comp   = [device]
    if random.random() < 0.15:
        others = [d for d in DEVICES if d != device]
        comp += random.sample(others, k=1)

    return {
        "sku": sku,
        "title": title,
        "description": desc,
        "brand": brand,
        "category": cat,
        "price": price,
        "image_url": image_for(cat, sku),
        "compatible_with": comp,
    }


def main(n=600):
    with connect(DATABASE_URL, row_factory=dict_row) as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM embeddings_text;")
        cur.execute("DELETE FROM products;")
        per_cat = max(1, n // len(CATS))
        for cat in CATS:
            for _ in range(per_cat):
                it = mk_item(cat)
                cur.execute("""
                    INSERT INTO products (id, sku, title, description, brand, category, price, image_url, compatible_with, created_at)
                    VALUES (gen_random_uuid(), %s,%s,%s,%s,%s,%s,%s,%s,%s)
                    ON CONFLICT (sku) DO NOTHING
                """, (it["sku"], it["title"], it["description"], it["brand"], it["category"],
                      it["price"], it["image_url"], it["compatible_with"], datetime.utcnow()))
        conn.commit()
    print("Inserted consistent synthetic products.")

if __name__ == "__main__":
    main()
