"""Servidor de Robi: webhook de WhatsApp → plática con Gemini → solicitud con folio en la hoja (Apps Script)."""
import hmac
import os

import httpx
from fastapi import BackgroundTasks, FastAPI, Header, HTTPException, Request
from fastapi.responses import PlainTextResponse

from . import estado, robi, whatsapp

app = FastAPI(title="Robi · WhatsApp a sistema")


def _igual(a: str | None, b: str | None) -> bool:
    return bool(a) and bool(b) and hmac.compare_digest(a, b)


@app.get("/salud")
def salud():
    return {"ok": True, "negocio": robi.NEGOCIO["nombre"]}


@app.get("/webhook")
def verificar(request: Request):
    q = request.query_params
    if q.get("hub.mode") == "subscribe" and _igual(q.get("hub.verify_token"), os.environ.get("WA_VERIFY_TOKEN")):
        return PlainTextResponse(q.get("hub.challenge", ""))
    raise HTTPException(403)


@app.post("/webhook")
async def recibir(request: Request, tareas: BackgroundTasks):
    payload = await request.json()
    for tel, perfil, texto, mid in whatsapp.mensajes_entrantes(payload):
        tareas.add_task(atender, tel, perfil, texto, mid)
    return {"ok": True}


def registrar(datos: dict, tel: str) -> str:
    r = httpx.post(os.environ["GAS_URL"], json={"secreto": os.environ["GAS_SECRET"], "accion": "registrar", "telefono": tel, **datos},
                   timeout=40, follow_redirects=True)
    r.raise_for_status()
    j = r.json()
    if not j.get("folio"):
        raise RuntimeError(f"la hoja no devolvió folio: {j}")
    return j["folio"]


def atender(tel: str, perfil: str, texto: str, mid: str = "") -> None:
    p = estado.cargar(tel)
    if mid and mid in p["vistos"]:
        return  # Meta reintenta webhooks: no contestar dos veces
    p["vistos"].append(mid)
    if texto.strip().lower() == "#reiniciar":
        estado.borrar(tel)
        whatsapp.enviar_texto(tel, "Plática reiniciada.")
        return
    p["historial"].append({"de": "cliente", "texto": texto})
    out = robi.responder(p["historial"], p["folio"])
    p["datos"] = {k: out.get(k, "") for k in robi.CAMPOS}
    if out["listo"] and not p["folio"]:
        p["folio"] = registrar(p["datos"], tel)
        nombre = p["datos"]["nombre"].split()[0]
        respuesta = (f"{out['respuesta']}\n\nListo, {nombre}: tu solicitud quedó registrada con el folio *{p['folio']}*. "
                     f"Te avisamos por aquí en cuanto la agendemos.")
    else:
        respuesta = out["respuesta"]
    p["historial"].append({"de": "robi", "texto": respuesta})
    estado.guardar(tel, p)
    whatsapp.enviar_texto(tel, respuesta)


@app.post("/aviso")
async def aviso(request: Request, x_secreto: str | None = Header(default=None)):
    """La hoja (Apps Script) pide mandar un aviso al cliente cuando cambia el estado."""
    if not _igual(x_secreto, os.environ.get("AVISO_SECRET")):
        raise HTTPException(403)
    j = await request.json()
    whatsapp.enviar_texto(str(j["telefono"]), str(j["texto"]))
    return {"ok": True}
