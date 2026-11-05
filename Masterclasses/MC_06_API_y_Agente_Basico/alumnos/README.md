![Cabecera](../assets/cabecera_mlops.png)

# Taller: API con FastAPI y agente básico

Una API de catálogo con FastAPI, construida por capas, a la que se conecta un agente básico. Primero se entiende cada pieza en un cuaderno; después se trabaja sobre una plantilla ya montada.

## Contenido

```text
alumnos/
├── README.md                      # este enunciado
├── 01_intro_api_por_capas.ipynb   # cuaderno introductorio (conceptos con pruebas de juguete)
├── plantilla/                     # proyecto de partida
└── plantilla_tras_demo/           # punto de control: la plantilla con la demo ya completada
```

## Cómo se trabaja

### 1 · Cuaderno introductorio
Ábrelo en VS Code y ejecuta las celdas en orden. Cada apartado corresponde a un script del proyecto (`config.py`, `schemas.py`, `app.py`, `security.py`, `agente.py`) y se prueba **sin levantar ningún servidor**.

### 2 · Demo con la plantilla
Se prepara el entorno una vez (en la carpeta `plantilla/`):

```bash
python -m venv .venv
source .venv/bin/activate          # Git Bash / macOS / Linux
# .venv\Scripts\Activate.ps1       # Windows PowerShell
pip install -r requirements.txt
cp .env.example .env
uvicorn app:app --reload --port 8000
```

Usad **Python 3.10 o superior**. Swagger está en <http://127.0.0.1:8000/docs>.

En `plantilla/` ya están hechos `config.py`, `schemas.py`, `security.py` y `agente.py`, y en `app.py` las rutas `/health` y `GET /items`. En la demo se completan **en directo** los bloques `DEMO 1`, `DEMO 2` y `DEMO 3` de `app.py`.

> Si te pierdes durante la demo, copia `plantilla_tras_demo/app.py` sobre tu `app.py`: es la plantilla con la demo ya completada.

### 3 · Práctica
Implementáis los bloques `TODO 1`, `TODO 2` y `TODO 3` de `app.py`:

| Bloque | Endpoint | Qué debe hacer |
|--------|----------|----------------|
| TODO 1 | `DELETE /items/{item_id}` | Borrar un ítem; 404 si no existe; protegido con la API key |
| TODO 2 | `PUT /items/{item_id}` | Actualizar un ítem; 400 si el id del cuerpo no coincide con el de la ruta; 404 si no existe; protegido con la API key |
| TODO 3 | `GET /items/search?q=...` | Devolver los ítems cuyo nombre contiene `q`, sin distinguir mayúsculas |
| Ampliación | `GET /items/search?q=...&max_price=...` | Filtrar también por precio máximo (`max_price` opcional, mayor que 0) |

Con la API arrancada, en otra terminal (con el mismo entorno activo):

```bash
python probar.py
```

Cada línea indica a qué bloque pertenece. Al empezar veréis en verde solo lo que ya viene dado; el objetivo es el máximo posible. Tras cada bloque, probad también la ruta en Swagger.

## Sobre el agente

`agente.py` ya está hecho. Por defecto funciona en modo `fake` (`AGENT_MODE=fake` en el `.env`): responde con datos del catálogo **sin llamar a ningún servicio externo**, así que no necesitáis clave ni cuota. Si queréis probar con un modelo real, poned `AGENT_MODE=gemini` y vuestra `GEMINI_API_KEY` en el `.env`.

La clave de la API (`API_KEY`) y la de Gemini (`GEMINI_API_KEY`) son cosas distintas: la primera la inventáis vosotros y protege vuestra API; la segunda es de Google y solo la usa el servidor.

## Normas

- No modifiquéis `probar.py` ni `agente.py`.
- Si algo falla dentro del agente, **nunca devolváis el texto del error** al cliente (502 genérico y el detalle al log).
- Si cambiáis el `.env`, reiniciad `uvicorn`: `--reload` vigila los `.py`, no el `.env`.
- No subáis vuestro `.env` a ningún repositorio (ya está en el `.gitignore`).
- Esta práctica no es obligatoria ni se puntúa: sirve para afianzar conceptos.
