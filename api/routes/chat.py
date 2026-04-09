"""
Enrutador de chat - Conversación con IA, historial y gestión de memoria.

Proporciona endpoints para:
- Enviar mensajes y obtener respuestas
- Recuperar historial de conversación
- Limpiar historial de usuario
"""
import logging
import os
from typing import Optional, Dict, Any, List

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.services.auth_service import verify_token
from app.services.memory_service import MemoryService
from app.services.file_service import FileService
from app.core.orchestrator import run
from app.db.database import get_db
from config.settings import UPLOAD_DIR

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    """Esquema de solicitud de chat."""

    message: str = Field(..., min_length=1, max_length=10000)
    file_id: Optional[str] = Field(None, description="ID de archivo a incluir como contexto")

    class Config:
        """Configuración de Pydantic."""

        json_schema_extra = {
            "example": {
                "message": "¿Cuáles son los puntos principales del documento?",
                "file_id": None,
            }
        }


class ChatResponse(BaseModel):
    """Esquema de respuesta de chat."""

    response: str
    user_message: str
    timestamp: str


@router.post("/")
def chat(
    body: ChatRequest,
    authorization: str = Header(..., description="Bearer <token>"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Endpoint principal de chat.

    Procesa mensaje del usuario, incorpora contexto de archivo opcional y
    retorna respuesta de IA con historial actualizado.

    Requiere header: Authorization: Bearer <token>

    Args:
        body (ChatRequest): Mensaje y file_id opcional.
        authorization (str): Header de autorización (Bearer token).
        db (Session): Sesión de base de datos.

    Returns:
        Dict[str, Any]: Respuesta de IA, mensaje original y timestamp.

    Raises:
        HTTPException: 401 si token es inválido.
        HTTPException: 400 si mensaje está vacío.
        HTTPException: 404 si archivo no existe.
        HTTPException: 500 en error procesando mensaje.
    """
    logger.debug(f"Chat solicitado con authorization header presente")

    # Validar formato de token
    if not authorization.startswith("Bearer "):
        logger.warning(f"Formato de token inválido en chat")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Formato de token inválido. Usa: Bearer <token>",
        )

    # Extraer y verificar token
    token = authorization.removeprefix("Bearer ").strip()
    try:
        data = verify_token(token)
        user_id = data["user_id"]
        logger.debug(f"Token verificado para user_id={user_id}")
    except Exception as e:
        logger.warning(f"Token inválido: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
        )

    # Validar mensaje
    if not body.message.strip():
        logger.warning(f"Intento de chat con mensaje vacío para user_id={user_id}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El mensaje no puede estar vacío",
        )

    logger.info(f"Chat iniciado para user_id={user_id}, mensage_len={len(body.message)}")

    # Procesar contexto de archivo si se proporciona
    file_context = ""
    if body.file_id:
        logger.debug(f"Buscando archivo con ID={body.file_id}")
        try:
            if not os.path.exists(UPLOAD_DIR):
                logger.debug(f"Directorio {UPLOAD_DIR} no existe")
            else:
                files = os.listdir(UPLOAD_DIR)
                target_file = None

                # Buscar archivo del usuario
                for f in files:
                    if body.file_id in f and f.startswith(f"{user_id}_"):
                        target_file = os.path.join(UPLOAD_DIR, f)
                        break

                if target_file:
                    logger.debug(f"Archivo encontrado: {target_file}")
                    file_content = FileService.read_file(target_file)
                    # Limitar contexto a 3000 caracteres
                    file_context = (
                        f"\n\n[CONTENIDO DE ARCHIVO]:\n{file_content[:3000]}\n[FIN ARCHIVO]\n"
                    )
                    logger.info(f"Contexto de archivo agregado ({len(file_context)} chars)")
                else:
                    logger.warning(f"Archivo con ID={body.file_id} no encontrado para user_id={user_id}")
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Archivo no encontrado o no es propiedad del usuario",
                    )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error leyendo archivo {body.file_id}: {e}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Error leyendo archivo",
            )

    # Combinar mensaje con contexto
    full_message = body.message + file_context

    # Ejecutar orquestador
    try:
        result = run(user_id, full_message, db)
        logger.info(f"✓ Chat completado exitosamente para user_id={user_id}")
        return result
    except Exception as e:
        logger.error(f"Error procesando chat para user_id={user_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error procesando mensaje",
        )


@router.get("/history")
def get_history(
    limit: int = 20,
    authorization: str = Header(..., description="Bearer <token>"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Recupera el historial de conversación del usuario.

    Args:
        limit (int): Cantidad máxima de mensajes (default: 20).
        authorization (str): Header de autorización (Bearer token).
        db (Session): Sesión de base de datos.

    Returns:
        Dict[str, Any]: Lista de mensajes con rol, contenido y timestamp.

    Raises:
        HTTPException: 401 si token es inválido.
    """
    logger.debug(f"Historial solicitado, limit={limit}")

    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Formato de token inválido. Usa: Bearer <token>",
        )

    token = authorization.removeprefix("Bearer ").strip()
    try:
        data = verify_token(token)
        user_id = data["user_id"]
    except Exception as e:
        logger.warning(f"Token inválido en get_history: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
        )

    try:
        memory = MemoryService(db)
        messages = memory.get_context(user_id, limit=limit)
        logger.info(f"✓ Historial recuperado para user_id={user_id}: {len(messages)} mensajes")
        return {
            "messages": [
                {
                    "role": m.role,
                    "content": m.content,
                    "created_at": m.created_at.isoformat(),
                }
                for m in messages
            ]
        }
    except Exception as e:
        logger.error(f"Error recuperando historial: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error recuperando historial",
        )


@router.delete("/history")
def clear_history(
    authorization: str = Header(..., description="Bearer <token>"),
    db: Session = Depends(get_db),
) -> Dict[str, str]:
    """
    Limpia el historial de conversación del usuario.

    Args:
        authorization (str): Header de autorización (Bearer token).
        db (Session): Sesión de base de datos.

    Returns:
        Dict[str, str]: Mensaje de confirmación.

    Raises:
        HTTPException: 401 si token es inválido.
    """
    logger.debug(f"Limpieza de historial solicitada")

    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Formato de token inválido. Usa: Bearer <token>",
        )

    token = authorization.removeprefix("Bearer ").strip()
    try:
        data = verify_token(token)
        user_id = data["user_id"]
    except Exception as e:
        logger.warning(f"Token inválido en clear_history: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
        )

    try:
        memory = MemoryService(db)
        memory.clear(user_id)
        logger.info(f"✓ Historial limpiado para user_id={user_id}")
        return {"message": "Historial borrado"}
    except Exception as e:
        logger.error(f"Error limpiando historial: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error limpiando historial",
        )

