# storage.py
from __future__ import annotations
import json, os, tempfile, shutil
from pathlib import Path
from typing import Dict, List, Optional

DB_DIR = Path("data")
DB_PATH = DB_DIR / "items.json"

def _empty_db() -> Dict:
    return {"seq": 0, "items": []}  # seq = último id usado

def load_db() -> Dict:
    if not DB_PATH.exists():
        return _empty_db()
    try:
        with DB_PATH.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or "items" not in data or "seq" not in data:
            return _empty_db()
        return data
    except Exception:
        # si el archivo está corrupto, empezamos limpio (y no rompemos la app)
        return _empty_db()

def _atomic_write(text: str) -> None:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    tmp_fd, tmp_name = tempfile.mkstemp(prefix="items_", suffix=".json", dir=str(DB_DIR))
    with os.fdopen(tmp_fd, "w", encoding="utf-8") as tmp:
        tmp.write(text)
    # backup opcional
    if DB_PATH.exists():
        shutil.copy2(DB_PATH, DB_PATH.with_suffix(".json.bak"))
    os.replace(tmp_name, DB_PATH)

def save_db(db: Dict) -> None:
    payload = json.dumps(db, ensure_ascii=False, indent=2)
    _atomic_write(payload)

def next_id(db: Dict) -> int:
    db["seq"] = int(db.get("seq", 0)) + 1
    return db["seq"]

def add_item(db: Dict, item: Dict) -> Dict:
    item = dict(item)
    item["id"] = next_id(db)
    db["items"].append(item)
    return item

def get_item(db: Dict, item_id: int) -> Optional[Dict]:
    for it in db["items"]:
        if int(it["id"]) == int(item_id):
            return it
    return None

def update_item(db: Dict, item_id: int, fields: Dict) -> Optional[Dict]:
    it = get_item(db, item_id)
    if not it:
        return None
    it.update(fields)
    return it

def delete_item(db: Dict, item_id: int) -> bool:
    before = len(db["items"])
    db["items"] = [it for it in db["items"] if int(it["id"]) != int(item_id)]
    return len(db["items"]) < before

def search_items(db: Dict, *, name: str = "", category: str = "") -> List[Dict]:
    n = name.strip().casefold()
    c = category.strip().casefold()
    def match(it: Dict) -> bool:
        return (not n or n in str(it.get("nombre","")).casefold()) and \
               (not c or c == str(it.get("categoria","")).casefold())
    return [it for it in db["items"] if match(it)]