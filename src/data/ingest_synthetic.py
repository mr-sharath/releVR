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
    title  = mk_title(brand, cat, device)
    desc   = f"{title} – compatible with {device}. Premium build, lightweight."
    price  = pick_price(cat)
    comp = [device]
    if random.random() < 0.15:
        others = [d for d in DEVICES if d != device]
        comp += random.sample(others, k=1)
    return {
        "sku": mk_sku(), "title": title, "description": desc, "brand": brand,
        "category": cat, "price": price,
        "image_url": "https://picsum.photos/seed/" + uuid.uuid4().hex[:6] + "/640/640",
        "compatible_with": comp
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
