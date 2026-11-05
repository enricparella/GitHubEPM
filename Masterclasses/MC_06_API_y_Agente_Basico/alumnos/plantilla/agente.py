"""Agente básico: UNA llamada al LLM, con el catálogo dentro del prompt.

Está dado: no hay que modificarlo. Recibe la pregunta y la lista de ítems
y devuelve un texto. Con AGENT_MODE=fake no llama a Gemini (cero cuota).
"""
import logging

import config

logger = logging.getLogger("api")

SYSTEM_PROMPT = (
    "Eres el asistente de una tienda. Responde en español, en una o dos frases, "
    "usando SOLO el catálogo que se te da. Si el producto no está, dilo."
)


def _catalogo(items) -> str:
    return "\n".join(f"- {i.name}: {i.price:.2f} €" for i in items) or "(catálogo vacío)"


def _responder_fake(pregunta: str, items) -> str:
    q = pregunta.lower()
    encontrados = [i for i in items if i.name.lower() in q]
    if encontrados:
        return " ".join(f"{i.name} cuesta {i.price:.2f} €." for i in encontrados)
    return f"Tenemos {len(items)} productos: " + ", ".join(i.name for i in items) + "."


def responder(pregunta: str, items) -> str:
    if config.AGENT_MODE == "fake":
        return _responder_fake(pregunta, items)

    if not config.GEMINI_API_KEY:
        raise RuntimeError("Falta GEMINI_API_KEY en el .env")
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=config.GEMINI_API_KEY)
    resp = client.models.generate_content(
        model=config.GEMINI_MODEL,
        contents=f"Catálogo:\n{_catalogo(items)}\n\nPregunta: {pregunta}",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.2,
            http_options=types.HttpOptions(timeout=config.AGENT_TIMEOUT_SECONDS * 1000),
        ),
    )
    return (resp.text or "").strip()
