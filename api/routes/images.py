"""
Enrutador de generación de imágenes - Crea imágenes a partir de prompts.

Proporciona endpoints para:
- Generación de imágenes con prompts de texto
- Listado de imágenes del usuario
"""
import logging
import os
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.services.auth_service import verify_token
from app.services.image_service import ImageService
from config.settings import UPLOAD_DIR

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/images", tags=["images"])


class ImageRequest(BaseModel):
    """Esquema de solicitud de generación de imagen."""

    prompt: str = Field(
        ..., min_length=1, max_length=1000, description="Descripción de la imagen"
    )
    model: str = Field(
        default="stabilityai/stable-diffusion-2-1",
        description="Modelo de generación a usar",
    )

    class Config:
        """Configuración de Pydantic."""

        json_schema_extra = {
            "example": {
                "prompt": "Un gato futurista en una ciudad ciberpunk",
                "model": "stabilityai/stable-diffusion-2-1",
            }
        }


@router.post("/generate")
def generate_image(
    body: ImageRequest,
    authorization: str = Header(..., description="Bearer <token>"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Genera una imagen a partir de un prompt de texto.

    Usa API de HuggingFace con modelos de difusión estable.
    Guarda la imagen en el servidor y retorna ruta y metadatos.

    Args:
        body (ImageRequest): Prompt y modelo de generación.
        authorization (str): Header Authorization (Bearer token).
        db (Session): Sesión de base de datos.

    Returns:
        Dict[str, Any]: ID imagen, prompt, modelo, ruta y tamaño.

    Raises:
        HTTPException: 401 si token inválido.
        HTTPException: 400 si prompt vacío.
        HTTPException: 503 si servicio de generación no disponible.
        HTTPException: 500 en error procesando solicitud.
    """
    logger.debug(f"Generación de imagen solicitada")

    # Validar token
    if not authorization.startswith("Bearer "):
        logger.warning("Formato de token inválido en generate_image")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Formato de token inválido. Usa: Bearer <token>",
        )

    token = authorization.removeprefix("Bearer ").strip()
    try:
        data = verify_token(token)
        user_id = data["user_id"]
        logger.debug(f"Token verificado para user_id={user_id}")
    except Exception as e:
        logger.warning(f"Token inválido en generate_image: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
        )

    # Validar prompt
    if not body.prompt.strip():
        logger.warning(f"Generación solicitada con prompt vacío")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El prompt no puede estar vacío",
        )

    logger.info(
        f"Generando imagen para user_id={user_id}, prompt_len={len(body.prompt)}"
    )

    try:
        # Generar imagen
        image_bytes = ImageService.generate(body.prompt, body.model)
        logger.debug(f"Imagen generada: {len(image_bytes)} bytes")

        # Crear directorio si no existe
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        # Guardar imagen con ID único
        image_id = str(uuid.uuid4())
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        image_path = os.path.join(
            UPLOAD_DIR, f"{user_id}_img_{image_id}_{timestamp}.png"
        )

        saved_path = ImageService.save_image(image_bytes, image_path)
        logger.info(
            f"✓ Imagen guardada: user_id={user_id}, image_id={image_id}, size={len(image_bytes)}"
        )

        return {
            "image_id": image_id,
            "prompt": body.prompt,
            "model": body.model,
            "path": saved_path,
            "size": len(image_bytes),
        }

    except RuntimeError as e:
        logger.error(f"Servicio de generación no disponible: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Servicio de generación no disponible: {str(e)}",
        )
    except Exception as e:
        logger.error(f"Error generando imagen: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error generando imagen",
        )


@router.get("/list")
def list_images(
    authorization: str = Header(..., description="Bearer <token>"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Lista todas las imágenes generadas por el usuario.

    Retorna información de metadata (tamaño, ruta) de cada imagen.

    Args:
        authorization (str): Header Authorization (Bearer token).
        db (Session): Sesión de base de datos.

    Returns:
        Dict[str, Any]: Lista de imágenes con metadata.

    Raises:
        HTTPException: 401 si token inválido.
    """
    logger.debug(f"Listado de imágenes solicitado")

    # Validar token
    if not authorization.startswith("Bearer "):
        logger.warning("Formato de token inválido en list_images")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Formato de token inválido. Usa: Bearer <token>",
        )

    token = authorization.removeprefix("Bearer ").strip()
    try:
        data = verify_token(token)
        user_id = data["user_id"]
    except Exception as e:
        logger.warning(f"Token inválido en list_images: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
        )

    try:
        images: List[Dict[str, Any]] = []
        if os.path.exists(UPLOAD_DIR):
            for f in os.listdir(UPLOAD_DIR):
                # Solo listar imágenes del usuario
                if f.startswith(f"{user_id}_img"):
                    path = os.path.join(UPLOAD_DIR, f)
                    try:
                        size = os.path.getsize(path)
                        images.append(
                            {
                                "filename": f,
                                "size": size,
                                "path": path,
                            }
                        )
                    except OSError as e:
                        logger.warning(f"Error obteniendo tamaño de {f}: {e}")

        logger.info(f"✓ Listado de imágenes para user_id={user_id}: {len(images)} imágenes")
        return {"images": images}

    except Exception as e:
        logger.error(f"Error listando imágenes: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error listando imágenes",
        )
