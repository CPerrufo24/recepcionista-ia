"""Robi: platica con el cliente y saca los datos de la solicitud con Gemini (AI Studio)."""
import json
import os
from pathlib import Path

import httpx

NEGOCIO = json.loads((Path(__file__).parent.parent / "negocio.json").read_text())
CAMPOS = ["nombre", "servicio", "detalle", "colonia"]

ESQUEMA = {
    "type": "OBJECT",
    "properties": {
        "respuesta": {"type": "STRING"},
        "nombre": {"type": "STRING"},
        "servicio": {"type": "STRING", "enum": NEGOCIO["servicios"] + ["Sin definir"]},
        "detalle": {"type": "STRING"},
        "colonia": {"type": "STRING"},
        "listo": {"type": "BOOLEAN"},
    },
    "required": ["respuesta", "nombre", "servicio", "detalle", "colonia", "listo"],
}


def instrucciones(folio: str | None) -> str:
    base = f"""Eres Robi, la recepcionista por WhatsApp de {NEGOCIO['nombre']} ({NEGOCIO['giro']}).
Horario: {NEGOCIO['horario']}. Servicios: {', '.join(NEGOCIO['servicios'])}.
Tu trabajo es convertir la plática en una solicitud. Necesitas: nombre, servicio (uno de la lista), detalle (qué le pasa al equipo o qué necesita) y colonia.
Reglas:
- Español de México, cálido y breve: 1 o 2 frases por mensaje, sin emojis.
- Pide solo lo que falte, de uno o dos datos a la vez. No repitas lo que ya te dijeron.
- Deduce el servicio de lo que cuenta (gotea, no enfría, hace ruido = Reparación; limpieza = Mantenimiento; poner uno nuevo = Instalación).
- No des precios ni prometas horarios exactos: el taller confirma la cita.
- Cuando ya tengas los cuatro datos, pon listo=true y en respuesta solo un agradecimiento corto (el folio lo agrega el sistema).
- Devuelve siempre los datos que ya conoces (vacío si no; servicio=\"Sin definir\" si aún no se sabe)."""
    if folio:
        base += f"\nEsta persona YA tiene la solicitud {folio} registrada. No pidas datos otra vez: responde su duda y recuérdale que el taller le avisa por aquí. listo=false."
    return base


def responder(historial: list[dict], folio: str | None = None) -> dict:
    modelo = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
    cuerpo = {
        "systemInstruction": {"parts": [{"text": instrucciones(folio)}]},
        "contents": [{"role": "user" if m["de"] == "cliente" else "model", "parts": [{"text": m["texto"]}]} for m in historial],
        "generationConfig": {"responseMimeType": "application/json", "responseSchema": ESQUEMA, "temperature": 0.4},
    }
    r = httpx.post(url, json=cuerpo, headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]}, timeout=40)
    if r.status_code != 200:
        raise RuntimeError(f"Gemini {r.status_code}: {r.text[:400]}")
    texto = r.json()["candidates"][0]["content"]["parts"][0]["text"]
    out = json.loads(texto)
    if out.get("servicio") == "Sin definir":
        out["servicio"] = ""
    out["listo"] = bool(out.get("listo")) and all(str(out.get(k, "")).strip() for k in CAMPOS)
    return out
