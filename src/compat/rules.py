import re
KEY2CAT = [
    (r"\b(head\s*strap|strap|halo)\b", "Head Straps"),
    (r"\b(case|carry|travel)\b", "Cases"),
    (r"\b(dock|charging\s*dock|charger|charge)\b", "Charging Docks"),
    (r"\b(cable|link)\b", "Cables"),
    (r"\b(cushion|face\s*pad|pad)\b", "Face Cushions"),
    (r"\b(headset)\b", "Headsets"),
    (r"\b(3d\s*print|filament|nozzle|build\s*plate|enclosure)\b", "3D Printer Accessories")
]

def infer_category_from_query(q: str) -> str | None:
    ql = q.lower()
    for pat, cat in KEY2CAT:
        if re.search(pat, ql):
            return cat
    return None
