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

# src/compat/rules.py
from typing import Optional

NICKNAMES = {
    "quest3": "Meta Quest 3",
    "quest 3": "Meta Quest 3",
    "meta quest 3": "Meta Quest 3",

    "psvr2": "PS VR2",
    "ps vr2": "PS VR2",
    "vr2": "PS VR2",

    "pico": "PICO 4",
    "pico4": "PICO 4",
    "pico 4": "PICO 4",

    "dpvr": "DPVR E4",
    "e4": "DPVR E4",
}

def normalize_device(s: Optional[str]) -> Optional[str]:
    if not s:
        return None
    key = s.strip().lower()
    return NICKNAMES.get(key, s.strip())

def infer_category_from_query(q: str) -> str | None:
    ql = q.lower()
    for pat, cat in KEY2CAT:
        if re.search(pat, ql):
            return cat
    return None
