# Masterclass – Sprint 15: API y Agente Básico

> Clase impartida por Hugo. Sprint 15, sesión de jueves en formato Masterclass.
> Formato: apuntes breves con timestamps.

---

## 🎯 Ideas claves
- Una API mínima se construye con 5 módulos independientes: `config.py`, `schemas.py`, `app.py`, `security.py` y `agent.py`.
- `schemas.py` estandariza y valida los datos antes de que lleguen a la lógica; lo que no cumple las reglas se rechaza con un 422 automático sin escribir código extra.
- Las dependencias de seguridad en FastAPI se declaran en el decorador del endpoint y actúan como barrera previa, separada de la lógica de negocio.

---

## 📑 Índice
1. Los 5 módulos de una API mínima
2. `config.py` y `schemas.py`: configuración y validación
3. `app.py`: rutas, endpoints y códigos de estado
4. `security.py` y `agent.py`: protección y lógica del agente

---

## 1. Los 5 módulos de una API mínima  ⏱ 00:07–00:12

Toda API orientada a agentes necesita, como mínimo, estos cinco scripts:

| Módulo | Responsabilidad |
|---|---|
| `config.py` | Secretos y constantes de configuración, fuera del código |
| `schemas.py` | Forma y validación de los datos que entran y salen |
| `app.py` | Rutas, endpoints y códigos de estado HTTP |
| `security.py` | Dependencia que protege las rutas antes de ejecutarlas |
| `agent.py` | Lógica de la llamada al agente o servicio externo |

El flujo general: cliente → validación (422 si falla) → seguridad (401 si falla) → lógica de negocio → agente (502 si falla) → respuesta.

---

## 2. `config.py` y `schemas.py`: configuración y validación  ⏱ 00:12–00:42

**`config.py`** carga variables de entorno con `os.getenv` y `load_dotenv`. Conviene devolver `None` —no string vacío— cuando una clave no existe: así se distinguen los casos *clave ausente*, *clave vacía* y *clave errónea* y se puede programar cada uno por separado.

**`schemas.py`** define los modelos Pydantic que describen los datos. En este ejemplo hay tres clases:

- `Item` — objeto de inventario; hereda de `BaseModel` con `id` (entero ≥ 1), `name` (1–100 chars) y `price` (float > 0).
- `AskIn` — texto de pregunta que llega al agente.
- `AskOut` — respuesta que devuelve el agente.

Pydantic comprueba la forma antes de que el código toque el dato. Si falla, FastAPI responde con 422 de forma automática.

💡 cada módulo gestiona sus propios errores; los códigos HTTP de lógica de negocio van en `app.py`, no en `schemas.py`.

---

## 3. `app.py`: rutas, endpoints y códigos de estado  ⏱ 00:42–00:57

Los endpoints se declaran con decoradores (`@app.get`, `@app.post`, …) que vinculan una ruta a una función. Los parámetros de tipo `Query` —como `skip` y `limit` para paginación— los rellena el usuario; los de tipo cuerpo llegan en el JSON de la petición. Ninguno de los dos debería transportar la API key: eso va en cabecera.

Códigos de estado más usados en el proyecto:

- `200` éxito general · `201` recurso creado · `400` petición incorrecta del cliente
- `401` clave ausente o inválida · `404` recurso no encontrado · `409` conflicto (ID duplicado)
- `422` datos fuera del modelo · `502` fallo del servicio dependiente (p. ej. el agente)

⚠️ declarar siempre las rutas fijas antes que las variables con el mismo prefijo; de lo contrario FastAPI interpreta el segmento fijo como valor del parámetro variable (`/tareas/pendientes` colisiona con `/tareas/{id}` si se declara después).

---

## 4. `security.py` y `agent.py`: protección y lógica del agente  ⏱ 00:58–01:08

**`security.py`** define la función `requiere_api_key`, que comprueba la clave antes de ejecutar la ruta. Se añade al decorador con `dependencies=[Depends(requiere_api_key)]`. Si la clave es ausente o inválida, lanza una excepción HTTP y la ruta ni se ejecuta. Es posible tener varias dependencias para distintos niveles de acceso (gratuito, registrado, de pago).

**`agent.py`** encapsula la función `responder`, que recibe la pregunta y el contexto, llama al agente y devuelve texto. La API no necesita saber cómo funciona el agente internamente. En el proyecto de hoy se usa el modo `FAKE` —configurado con `AGENT_MODE=fake` en el `.env`— para evitar consumo de créditos; las respuestas vienen de lógica local.

```python
@app.post("/preguntar", dependencies=[Depends(requiere_api_key)])
def preguntar(cuerpo: AskIn):
    texto = cuerpo.pregunta.strip().lower()
    if not texto:
        raise HTTPException(status_code=400, detail="La pregunta no puede estar vacía.")
    return responder(texto, items_db)
```

📌 `agent.py` se puede sustituir o ampliar sin tocar `app.py`; la API solo llama a `responder()`.

---

## ❓ Dudas resueltas en clase

- **¿Hay un "cajón de sastre" que capture todo lo que no esté definido?** — No. Lo que no se define rompe el código con una excepción. `schemas.py` atrapa la forma esperada; lo que no encaja devuelve un 422 vía Pydantic.
- **¿Los errores HTTP (404, 429…) van también en `schemas.py`?** — No: `schemas.py` solo valida la forma del dato. Los códigos de lógica de negocio se lanzan con `HTTPException` dentro del endpoint correspondiente en `app.py`.

---

## 📅 Pendiente para la práctica

- Construir los endpoints `PUT` y `DELETE` sobre `MC06_API_y_agente_basico/alumnos/plantilla`.
- Verificar el resultado ejecutando `probar.py` desde la raíz de la carpeta de trabajo.
