# recepcionista-ia — roadmap

Recepcionista telefónica con IA de **RobinnovaLab** (la empresa de Carlos: automatización e IA para empresas, robótica y programación para jóvenes, formación en IA para profesionales). Contesta, averigua quién llama y qué necesita, y lo pasa al agente del área correcta con el contexto, sin volver a preguntar. Es a la vez la recepcionista real que le falta a RobinnovaLab y su mejor demo: un cliente que pide "agentes de IA para atención" la puede probar llamando. (Cambio del 2026-10-26: antes era una empresa ficticia.) Nota en el vault: `01 Proyectos/recepcionista-ia.md`.

## Reglas
- **Se escribe desde cero.** Se inspira en la arquitectura de `agente-voz` (trabajo en CICSA), pero no se copia código, prompts, datos, cuentas ni credenciales de ese repo ni de la empresa. Nada que mencione a CICSA.
- Cuentas propias: Vapi y Twilio (número propio) a nombre de Carlos. Las de la demo de CICSA son de la empresa.
- La única persona real a la que se pasa algo es Carlos (aviso o transferencia, por decidir). Nada de datos de clientes en el repo: las llamadas y leads van a almacenamiento propio ignorado por git.
- Repo en la cuenta `CPerrufo24` (comprobar `git config user.email` = perrufo.cyv@gmail.com antes del primer commit).

## Arquitectura (por decidir en detalle)
- Voz: Vapi pone audio, STT y TTS; el número de Twilio propio se importa a Vapi.
- Backend FastAPI como "director": recibe los eventos de Vapi y responde con `assistant-overrides` (los guiones viven en el código y se cambian sin tocar Vapi).
- Router: un agente recepcionista saca nombre, empresa y motivo platicando, y pasa a especialistas (ventas, soporte, quejas, recados) con esos datos inyectados.
- Después: panel por departamento (Next.js), WhatsApp, patrones de resiliencia (circuit breaker, store & forward). A futuro, opción de mover la voz a la pila de TrivVOIP (Asterisk ARI) para bajar costos.
- Despliegue: el Servidor propio (Lenovo, Cloudflare Tunnel) cuando esté listo; mientras, local con un túnel.

## Áreas de RobinnovaLab (propuesta)
Salen del formulario de contacto de la landing, para que llamada, chatbot y formulario hablen el mismo idioma:
- **Recepción:** saluda como RobinnovaLab, saca nombre, empresa o escuela, contacto y motivo, y enruta.
- **Empresas (transformación operativa):** entiende el problema (Excel, WhatsApp, personas clave), lo califica y agenda un diagnóstico con Carlos. Tono B2B, sin dar precios.
- **Programas STEAM para jóvenes (9 a 18 años):** habla con padres o escuelas: edad, nivel (básico, intermedio, avanzado), presencial o en línea, robótica con Arduino y LEGO, programación. Deja el interés registrado.
- **Formación en IA para profesionales:** docentes y profesionales sin conocimientos técnicos; talleres presenciales o en línea.
- **Recados y otros:** toma el recado y avisa a Carlos.
Respuesta prometida igual que en la web: menos de 24 horas en días hábiles.

## Fases
1. Cuentas propias de Vapi y Twilio; número gratuito de la cuenta de prueba de Twilio, importado a Vapi y con el cel de Carlos verificado. **(Carlos, pendiente)**
2. Guiones de RobinnovaLab a partir de la landing (`Robinnovalab-page`): recepcionista + áreas (ver abajo).
3. Backend mínimo + router entre áreas: un número que contesta y clasifica.
4. Registro de llamadas y panel por departamento.
5. Despliegue en el Servidor y enlace para compartir.

## Pendientes al retomar
- **Giro (2026-12-03, sesión de VideosPromocionales):** primero va **Robi por WhatsApp** (no voz) como el paquete **«WhatsApp a sistema» ($3,500)**: el cliente escribe al WhatsApp del negocio, Robi platica, Gemini saca los datos y la solicitud queda con folio en la hoja del negocio; los avisos de estado y recordatorios salen por WhatsApp. La demo usa el negocio ficticio «Aire Fresco» (`negocio.json`) y la misma hoja y Apps Script de la demo del paquete Formulario (`VideosPromocionales/06-formulario-sistema/apps-script/Codigo.gs`, `doPost` + `avisoWA_`). La voz (Vapi/Twilio) queda para después.
- **Código (hecho 2026-12-03):** `app/main.py` (FastAPI: `GET/POST /webhook` de Meta, `POST /aviso` con secreto para la hoja, `/salud`), `app/robi.py` (Gemini `gemini-3.8-flash` por AI Studio con esquema JSON; deduce el servicio, pide solo lo que falta), `app/whatsapp.py` (Cloud API; `WA_DRY=1` solo imprime), `app/estado.py` (pláticas en SQLite `robi.db`, ignorado; evita contestar dos veces los reintentos de Meta; `#reiniciar` borra la plática). Pruebas: `uv run pytest` (3 OK). Correr: `uv run --env-file .env uvicorn app.main:app --host 127.0.0.1 --port 8790`.
- **`.env` local (ignorado):** ya tiene GEMINI_API_KEY, WA_VERIFY_TOKEN, GAS_SECRET y AVISO_SECRET (los dos secretos también están en las propiedades del Apps Script). Faltan `WA_TOKEN`, `WA_PHONE_ID` (Meta) y `GAS_URL` (app web del Apps Script). Cambiar `WA_DRY=0` para enviar de verdad.
- **Falta (Carlos):** app de Meta con WhatsApp y número de prueba (su cel como destinatario; el token temporal dura 24 h); publicar el Apps Script como app web (Yo / Cualquier usuario); abrir el Funnel `tailscale funnel --bg --https=10000 http://127.0.0.1:8790`. Luego en Meta: webhook `https://mac-de-carlos.taila91cc8.ts.net:10000/webhook` + `WA_VERIFY_TOKEN`, suscribir el campo `messages`.
- **Después:** grabar el video del paquete (VideosPromocionales), token permanente (usuario del sistema), costo por mensaje de Meta para México antes de cotizar, y mudar al Servidor Lenovo.
- Sin servicios corriendo al cerrar el 2026-12-03 (Funnel apagado).
