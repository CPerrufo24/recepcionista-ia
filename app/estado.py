"""Pláticas por teléfono (SQLite). La base queda fuera de git (*.db)."""
import json
import os
import sqlite3
from pathlib import Path

RUTA = Path(os.environ.get("ROBI_DB", Path(__file__).parent.parent / "robi.db"))


def _con():
    c = sqlite3.connect(RUTA)
    c.execute("create table if not exists platica (tel text primary key, historial text, datos text, folio text, vistos text)")
    return c


def cargar(tel: str) -> dict:
    with _con() as c:
        f = c.execute("select historial, datos, folio, vistos from platica where tel=?", (tel,)).fetchone()
    if not f:
        return {"historial": [], "datos": {}, "folio": None, "vistos": []}
    return {"historial": json.loads(f[0]), "datos": json.loads(f[1]), "folio": f[2], "vistos": json.loads(f[3] or "[]")}


def guardar(tel: str, p: dict) -> None:
    with _con() as c:
        c.execute("insert or replace into platica values (?,?,?,?,?)",
                  (tel, json.dumps(p["historial"], ensure_ascii=False), json.dumps(p["datos"], ensure_ascii=False), p["folio"], json.dumps(p["vistos"][-50:])))


def borrar(tel: str) -> None:
    with _con() as c:
        c.execute("delete from platica where tel=?", (tel,))
