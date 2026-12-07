![Cabecera](./assets/cabecera_mlops.png)

# T_06 · API con FastAPI y agente básico

Taller de 2 horas sobre cómo se construye una API por capas y cómo se le conecta un agente básico.

```text
cliente (Swagger) ──HTTP──► API (FastAPI) ──► agente (1 llamada al LLM)
                              │
                              ├─ validación (Pydantic)  → 422
                              ├─ API key (Depends)      → 401
                              └─ negocio                → 404 · 409 · 400 · 502
```

## Estructura de la sesión

| Parte | Qué se hace |
|-------|-------------|
| 1 · Cuaderno introductorio | Se recorre `01_intro_api_por_capas.ipynb`: una explicación por apartados, uno por cada script, con pruebas de juguete |
| 2 · Demo con la plantilla | La plantilla ya trae `config`, `schemas`, `security` y `agente`; se completan en directo tres endpoints (DEMO 1-3) hasta tener la API funcionando |
| 3 · Práctica | Cada alumno implementa el resto de endpoints (TODO 1-3) y se comprueba con `probar.py` |

| Carpeta | Para quién | Qué hay |
|---------|-----------|---------|
| [`alumnos/`](./alumnos/) | Alumnos | Cuaderno, enunciado, `plantilla/` y `plantilla_tras_demo/` |
| [`profes/`](./profes/) | Equipo docente | Escaleta, guion de la demo, solución y errores frecuentes |

> Al copiar el material a un repo de alumnos se copia **solo `alumnos/`**.
