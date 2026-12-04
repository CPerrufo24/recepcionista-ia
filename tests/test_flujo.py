"""Prueba sin Meta ni Gemini: simula la plática y la hoja."""
import os

os.environ.update(WA_DRY="1", ROBI_DB=":memory:", GAS_URL="http://hoja", GAS_SECRET="s", AVISO_SECRET="a", WA_VERIFY_TOKEN="v", GEMINI_API_KEY="x")

from fastapi.testclient import TestClient  # noqa: E402

from app import main, robi, estado  # noqa: E402


def test_verificacion_webhook():
    c = TestClient(main.app)
    assert c.get("/webhook", params={"hub.mode": "subscribe", "hub.verify_token": "v", "hub.challenge": "123"}).text == "123"
    assert c.get("/webhook", params={"hub.mode": "subscribe", "hub.verify_token": "mal", "hub.challenge": "1"}).status_code == 403


def test_platica_hasta_folio(monkeypatch, tmp_path):
    monkeypatch.setattr(estado, "RUTA", tmp_path / "t.db")
    turnos = iter([
        {"respuesta": "¿Me compartes tu nombre y colonia?", "nombre": "", "servicio": "Reparación", "detalle": "gotea", "colonia": "", "listo": False},
        {"respuesta": "Gracias, Sofía.", "nombre": "Sofía Ramírez", "servicio": "Reparación", "detalle": "gotea", "colonia": "Roma Norte", "listo": True},
    ])
    monkeypatch.setattr(robi, "responder", lambda h, f=None: next(turnos))
    enviados, registros = [], []
    monkeypatch.setattr(main.whatsapp, "enviar_texto", lambda t, x: enviados.append(x))
    monkeypatch.setattr(main, "registrar", lambda d, t: registros.append(d) or "SOL-0043")
    main.atender("5215500000000", "Sofía", "se me descompuso el minisplit", "m1")
    main.atender("5215500000000", "Sofía", "Sofía Ramírez, Roma Norte", "m2")
    main.atender("5215500000000", "Sofía", "Sofía Ramírez, Roma Norte", "m2")  # reintento de Meta
    assert registros == [{"nombre": "Sofía Ramírez", "servicio": "Reparación", "detalle": "gotea", "colonia": "Roma Norte"}]
    assert len(enviados) == 2 and "SOL-0043" in enviados[-1]


def test_aviso_pide_secreto():
    c = TestClient(main.app)
    assert c.post("/aviso", json={"telefono": "1", "texto": "x"}).status_code == 403
    assert c.post("/aviso", json={"telefono": "1", "texto": "x"}, headers={"x-secreto": "a"}).json() == {"ok": True}
