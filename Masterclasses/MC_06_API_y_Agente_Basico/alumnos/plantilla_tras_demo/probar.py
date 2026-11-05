"""Comprobaciones por bloque. Uso (con la API arrancada, desde esta carpeta):

    python probar.py

Cada línea indica a qué bloque pertenece: "dado" (ya funciona), DEMO 1-3 (los
endpoints que se completan en la demo) y TODO 1-3 (los que hacéis vosotros).
Con AGENT_MODE=fake no gasta cuota de ningún servicio. Lee API_KEY de tu .env.
"""
import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv()

BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
KEY = os.getenv("API_KEY", "")
BAD = "clave-incorrecta-xyz"
resultados = []


def req(method, path, key=None, **kw):
    params = kw.pop("params", {})
    if key:
        params["api_key"] = key
    return requests.request(method, BASE + path, params=params, timeout=30, **kw)


def check(bloque, nombre, ok, detalle="", contar=True):
    if contar:
        resultados.append(ok)
    estado = "OK   " if ok else "FALLO"
    extra = "" if contar else "  (ampliación, no cuenta)"
    print(f"  [{estado}] {bloque:<7} {nombre}{extra}" + (f"   → {detalle}" if not ok and detalle else ""))


def cuerpo(r):
    try:
        return r.json()
    except ValueError:
        return None


def main():
    if not KEY:
        sys.exit("No hay API_KEY en tu .env (cópialo desde .env.example).")
    try:
        requests.get(BASE + "/health", timeout=3)
    except requests.RequestException:
        sys.exit(f"No puedo conectar con {BASE}. ¿Está uvicorn arrancado?")

    print(f"Probando {BASE}\n")
    r = req("GET", "/health")
    check("dado", "/health responde 200", r.status_code == 200, f"código {r.status_code}")
    r = req("GET", "/items", params={"limit": 3})
    check("dado", "GET /items?limit=3 devuelve 3 ítems", r.status_code == 200 and len(cuerpo(r) or []) == 3, f"código {r.status_code}")
    r = req("GET", "/items", params={"limit": 0})
    check("dado", "GET /items?limit=0 → 422", r.status_code == 422, f"código {r.status_code}")

    # --- DEMO 1 ---
    r = req("GET", "/items/1")
    check("DEMO 1", "GET /items/1 → 200 y es el Laptop", r.status_code == 200 and (cuerpo(r) or {}).get("name") == "Laptop", f"código {r.status_code}, cuerpo {r.text[:60]}")
    r = req("GET", "/items/9999")
    check("DEMO 1", "GET /items/9999 → 404", r.status_code == 404, f"código {r.status_code}, cuerpo {r.text[:60]}")

    # --- DEMO 2 ---
    nuevo = {"id": 901, "name": "Webcam", "price": 59.0}
    r = req("POST", "/items", KEY, json=nuevo)
    check("DEMO 2", "POST de un ítem nuevo → 201 y lo devuelve", r.status_code == 201 and (cuerpo(r) or {}).get("id") == 901, f"código {r.status_code}, cuerpo {r.text[:60]}")
    r = req("GET", "/items/901")
    check("DEMO 2", "el ítem creado se puede leer → 200", r.status_code == 200 and (cuerpo(r) or {}).get("name") == "Webcam", f"código {r.status_code}")
    r = req("POST", "/items", KEY, json=nuevo)
    check("DEMO 2", "POST con id repetido → 409", r.status_code == 409, f"código {r.status_code}")
    r = req("POST", "/items", json={"id": 902, "name": "Intruso", "price": 1})
    check("DEMO 2", "POST sin clave → 401", r.status_code == 401, f"código {r.status_code}")
    r = req("POST", "/items", BAD, json={"id": 902, "name": "Intruso", "price": 1})
    check("DEMO 2", "POST con clave incorrecta → 401", r.status_code == 401, f"código {r.status_code}")
    req("DELETE", "/items/902", KEY)  # limpieza por si algún intruso se coló

    # --- DEMO 3 ---
    q = {"question": "¿Cuánto cuesta el Teclado?"}
    r = req("POST", "/ask", json=q)
    check("DEMO 3", "/ask sin clave → 401", r.status_code == 401, f"código {r.status_code}")
    r = req("POST", "/ask", KEY, json={"question": "   "})
    check("DEMO 3", "/ask con pregunta vacía → 400", r.status_code == 400, f"código {r.status_code}")
    r = req("POST", "/ask", KEY, json=q)
    ok = r.status_code == 200 and bool((cuerpo(r) or {}).get("answer"))
    check("DEMO 3", "/ask con clave → 200 y respuesta", ok, f"código {r.status_code}, cuerpo {r.text[:80]}")
    if ok and os.getenv("AGENT_MODE", "fake") == "fake":
        check("DEMO 3", "(modo fake) la respuesta menciona el precio 49", "49" in r.json()["answer"])

    # --- TODO 1 · DELETE ---
    r = req("DELETE", "/items/901")
    check("TODO 1", "DELETE sin clave → 401", r.status_code == 401, f"código {r.status_code}")
    r = req("DELETE", "/items/901", KEY)
    check("TODO 1", "DELETE de un ítem existente → 200", r.status_code == 200 and (cuerpo(r) or {}).get("deleted") == 901, f"código {r.status_code}, cuerpo {r.text[:60]}")
    r = req("DELETE", "/items/901", KEY)
    check("TODO 1", "DELETE de un ítem que ya no existe → 404", r.status_code == 404, f"código {r.status_code}")

    # --- TODO 2 · PUT ---
    r = req("PUT", "/items/5", json={"id": 5, "name": "Ratón", "price": 26.0})
    check("TODO 2", "PUT sin clave → 401", r.status_code == 401, f"código {r.status_code}")
    r = req("PUT", "/items/5", KEY, json={"id": 5, "name": "Ratón", "price": 26.0})
    ok = r.status_code == 200 and (cuerpo(r) or {}).get("price") == 26.0
    check("TODO 2", "PUT de un ítem existente → 200 y lo devuelve actualizado", ok, f"código {r.status_code}, cuerpo {r.text[:60]}")
    lista = cuerpo(req("GET", "/items", params={"limit": 100})) or []
    precio = next((i.get("price") for i in lista if isinstance(i, dict) and i.get("id") == 5), None)
    check("TODO 2", "el cambio queda guardado en la lista", precio == 26.0, f"precio actual {precio}")
    req("PUT", "/items/5", KEY, json={"id": 5, "name": "Ratón", "price": 25.0})  # restaurar
    r = req("PUT", "/items/9999", KEY, json={"id": 9999, "name": "Nada", "price": 1})
    check("TODO 2", "PUT de un ítem que no existe → 404", r.status_code == 404, f"código {r.status_code}")
    r = req("PUT", "/items/5", KEY, json={"id": 6, "name": "Otro", "price": 1})
    check("TODO 2", "PUT con id del cuerpo distinto al de la ruta → 400", r.status_code == 400, f"código {r.status_code}")

    # --- TODO 3 · búsqueda ---
    r = req("GET", "/items/search", params={"q": "LAP"})
    b = cuerpo(r)
    ok = r.status_code == 200 and isinstance(b, list) and [i.get("name") for i in b] == ["Laptop"]
    check("TODO 3", "GET /items/search?q=LAP → [Laptop] (sin distinguir mayúsculas)", ok, f"código {r.status_code}, cuerpo {r.text[:60]}")
    r = req("GET", "/items/search", params={"q": "zzzz"})
    check("TODO 3", "búsqueda sin resultados → lista vacía", r.status_code == 200 and cuerpo(r) == [], f"código {r.status_code}, cuerpo {r.text[:60]}")
    r = req("GET", "/items/search", params={"q": "a", "max_price": 100})
    b = cuerpo(r)
    ok = r.status_code == 200 and isinstance(b, list) and {i.get("name") for i in b} == {"Auriculares", "Teclado", "Ratón"}
    check("TODO 3", "q=a&max_price=100 → Auriculares, Teclado y Ratón", ok, f"código {r.status_code}, cuerpo {r.text[:80]}", contar=False)

    n_ok = sum(resultados)
    print(f"\n{n_ok}/{len(resultados)} comprobaciones correctas.")
    sys.exit(0 if n_ok == len(resultados) else 1)


if __name__ == "__main__":
    main()
