import logging

from fastapi import Depends, FastAPI, HTTPException, Query

import agente
from schemas import AskIn, AskOut, Item
from security import require_api_key

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("api")

app = FastAPI(title="Catálogo de ítems + agente")

items_db: list[Item] = [
    Item(id=1, name="Laptop", price=999.0),
    Item(id=2, name="Smartphone", price=599.0),
    Item(id=3, name="Auriculares", price=79.0),
    Item(id=4, name="Teclado", price=49.0),
    Item(id=5, name="Ratón", price=25.0),
    Item(id=6, name="Monitor", price=199.0),
]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/items")
def list_items(skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100)):
    return items_db[skip : skip + limit]


# --- TODO 3 · búsqueda (va ANTES de /items/{item_id}: ¿sabes por qué?) ---
@app.get("/items/search")
def search_items(q: str = Query(min_length=1)):
    # TODO 3: devuelve la lista de ítems cuyo nombre contenga q (sin distinguir
    #   mayúsculas de minúsculas). Ejemplo: /items/search?q=lap -> [Laptop].
    # Ampliación: parámetro opcional max_price (float, mayor que 0) para filtrar
    #   también por precio máximo.
    return {"todo": "completa la búsqueda (TODO 3)"}


# --- DEMO 1 · leer un ítem por id (404) ---
@app.get("/items/{item_id}")
def get_item(item_id: int):
    for item in items_db:
        if item.id == item_id:
            return item
    raise HTTPException(status_code=404, detail="El ítem no existe")


# --- DEMO 2 · crear un ítem (201 / 409) y protegerlo con la API key ---
@app.post("/items", status_code=201, dependencies=[Depends(require_api_key)])
def create_item(item: Item):
    if any(i.id == item.id for i in items_db):
        raise HTTPException(status_code=409, detail="Ya existe un ítem con ese id")
    items_db.append(item)
    return item


# --- DEMO 3 · el agente (protegido: gasta cuota) ---
@app.post("/ask", response_model=AskOut, dependencies=[Depends(require_api_key)])
def ask(body: AskIn):
    question = body.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="La pregunta no puede estar vacía")
    try:
        answer = agente.responder(question, items_db)
    except Exception:
        logger.exception("Fallo del agente")
        raise HTTPException(status_code=502, detail="El agente no pudo responder; inténtalo más tarde")
    return AskOut(answer=answer)


# --- TODO 1 · borrar un ítem (protegido) ---
@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    # TODO 1: protege la ruta con la API key; borra el ítem y devuelve
    #   {"deleted": item_id}; si no existe, lanza un 404.
    return {"todo": "completa el borrado (TODO 1)"}


# --- TODO 2 · actualizar un ítem (protegido) ---
@app.put("/items/{item_id}")
def update_item(item_id: int, item: Item):
    # TODO 2: protege la ruta con la API key; si item.id no coincide con item_id,
    #   400; si el ítem no existe, 404; si existe, sustitúyelo en items_db y devuélvelo.
    return {"todo": "completa la actualización (TODO 2)"}
