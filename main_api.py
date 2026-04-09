"""
Punto de entrada principal de la aplicación Neuro AI.

Configura:
- Aplicación FastAPI
- Base de datos y modelos SQLAlchemy
- Middleware CORS
- Enrutadores para autenticación, chat, archivos e imágenes
- Endpoint de salud
"""
import logging
from typing import Dict, Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.database import Base, engine
from app.models.user import User      # noqa: F401  — necesario para que SQLAlchemy registre el modelo
from app.models.memory import Memory  # noqa: F401
from api.routes import auth, chat, files, images

logger = logging.getLogger(__name__)

# Crear tablas automáticamente al arrancar
try:
    Base.metadata.create_all(bind=engine)
    logger.info("Base de datos inicializada correctamente")
except Exception as e:
    logger.error(f"Error inicializando base de datos: {e}", exc_info=True)
    raise

app = FastAPI(
    title="Neuro AI",
    version="2.0.0",
    description="API de asistente IA con memoria, agentes, lectura de archivos y generación de imágenes",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger.info("CORS middleware configurado")

app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(files.router)
app.include_router(images.router)

logger.info("Todos los enrutadores incluidos")


@app.get("/health", tags=["health"])
def health() -> Dict[str, str]:
    """
    Verificación de salud de la aplicación.

    Returns:
        Dict[str, str]: Status de la aplicación.
    """
    logger.debug("Health check solicitado")
    return {"status": "ok"}