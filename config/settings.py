"""
Configuración centralizada de la aplicación Neuro AI.

Carga variables de entorno con valores por defecto seguros.
Valida configuración crítica al inicializar.

Variables de entorno:
    MODEL_NAME: Modelo LLM a usar (default: llama3)
    SECRET_KEY: Clave secreta para JWT (generada automáticamente si no existe)
    DATABASE_URL: URL de conexión a base de datos (default: sqlite:///./neuro.db)
    ACCESS_TOKEN_EXPIRE_HOURS: Tiempo de expiración del token (default: 24)
    HUGGINGFACE_API_KEY: Token de HuggingFace para generación de imágenes
    IMAGE_GENERATION_MODEL: Modelo de generación (default: stabilityai/stable-diffusion-2-1)
    MAX_FILE_SIZE: Tamaño máximo de archivo (default: 50MB)
    UPLOAD_DIR: Directorio para archivos subidos (default: ./uploads)
"""
import os
import secrets
import logging
from typing import Optional
from pathlib import Path
from dotenv import load_dotenv

# Cargar .env primero
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

logger = logging.getLogger(__name__)

# Configuración del modelo LLM
MODEL_NAME: str = os.getenv("MODEL_NAME", "llama3")
logger.info(f"Modelo LLM configurado: {MODEL_NAME}")

# Configuración de seguridad - JWT
SECRET_KEY: str = os.getenv("SECRET_KEY", "")
if not SECRET_KEY:
    SECRET_KEY = secrets.token_hex(32)
    logger.warning(
        "⚠️  SECRET_KEY no definida en entorno. Usando clave temporal. "
        "Define SECRET_KEY en variables de entorno para producción."
    )
else:
    logger.info("✓ SECRET_KEY cargada desde entorno")

# Configuración de base de datos
DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./neuro.db")
if "sqlite" in DATABASE_URL:
    logger.warning("⚠️  Usando SQLite (desarrollo). Para producción usa PostgreSQL.")
else:
    logger.info("✓ Usando base de datos en producción")

# Token JWT
ACCESS_TOKEN_EXPIRE_HOURS: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_HOURS", "24"))
logger.info(f"Tokens JWT expirarán en: {ACCESS_TOKEN_EXPIRE_HOURS}h")

ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
if ALGORITHM != "HS256":
    logger.warning("⚠️  Solo HS256 está permitido. Se fuerza HS256.")
    ALGORITHM = "HS256"

# Configuración de generación de imágenes
HUGGINGFACE_API_KEY: Optional[str] = os.getenv("HUGGINGFACE_API_KEY")
if not HUGGINGFACE_API_KEY:
    logger.warning(
        "⚠️  HUGGINGFACE_API_KEY no configurada. Generación de imágenes no disponible."
    )
else:
    logger.info("✓ API key de HuggingFace configurada")

IMAGE_GENERATION_MODEL: str = os.getenv(
    "IMAGE_GENERATION_MODEL", "stabilityai/stable-diffusion-2-1"
)
logger.info(f"Modelo de generación de imágenes: {IMAGE_GENERATION_MODEL}")

# Límites de archivo
MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", "50000000"))  # 50MB por defecto
MAX_FILE_SIZE_MB = MAX_FILE_SIZE // (1024 * 1024)
logger.info(f"Tamaño máximo de archivo: {MAX_FILE_SIZE_MB}MB")

# Directorio de carga
UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")
logger.info(f"Directorio de uploads: {UPLOAD_DIR}")
