"""Enviar mensajes por la WhatsApp Cloud API de Meta."""
import os

import httpx


def enviar_texto(telefono: str, texto: str) -> dict:
    if os.environ.get("WA_DRY") == "1":
        print(f"[WA_DRY] → {telefono}: {texto}")
        return {"dry": True}
    ver = os.environ.get("WA_API_VERSION", "v21.0")
    url = f"https://graph.facebook.com/{ver}/{os.environ['WA_PHONE_ID']}/messages"
    r = httpx.post(
        url,
        headers={"Authorization": f"Bearer {os.environ['WA_TOKEN']}"},
        json={"messaging_product": "whatsapp", "to": telefono, "type": "text", "text": {"body": texto}},
        timeout=20,
    )
    r.raise_for_status()
    return r.json()


def mensajes_entrantes(payload: dict):
    """Saca (telefono, nombre_perfil, texto, id) de cada mensaje de texto del webhook."""
    for entry in payload.get("entry", []):
        for ch in entry.get("changes", []):
            v = ch.get("value", {})
            perfiles = {c.get("wa_id"): c.get("profile", {}).get("name", "") for c in v.get("contacts", [])}
            for m in v.get("messages", []):
                if m.get("type") == "text":
                    yield m["from"], perfiles.get(m["from"], ""), m["text"]["body"], m.get("id", "")
