import logging

from fastapi import HTTPException, Query

import config

logger = logging.getLogger("api")


def require_api_key(api_key: str | None = Query(default=None)) -> str:
    if config.API_KEY is None:
        logger.error("API_KEY no configurada en el servidor")
        raise HTTPException(status_code=503, detail="Servicio no configurado")
    if api_key is None or api_key != config.API_KEY:
        logger.warning("Petición rechazada: api_key ausente o inválida")
        raise HTTPException(status_code=401, detail="API key inválida o ausente")
    return api_key
