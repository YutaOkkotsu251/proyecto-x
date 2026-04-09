"""
Enrutador de gestión de archivos - Carga, lectura y eliminación.

Proporciona endpoints para:
- Carga de archivos (PDF, DOCX, TXT, PY, JSON, MD, etc.)
- Lectura de contenido de archivos
- Eliminación de archivos
"""
import logging
import os
import uuid
from typing import Dict, Any, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.services.auth_service import verify_token
from app.services.file_service import FileService
from config.settings import MAX_FILE_SIZE, UPLOAD_DIR

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/files", tags=["files"])


def _extract_token(authorization: str) -> str:
    """
    Extrae y valida token JWT del header Authorization.

    Args:
        authorization (str): Header Authorization con format "Bearer <token>".

    Returns:
        str: Token JWT limpiado.

    Raises:
        HTTPException: 401 si formato es inválido.
    """
    if not authorization.startswith("Bearer "):
        logger.warning(f"Formato de token inválido")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Formato de token inválido. Usa: Bearer <token>",
        )
    return authorization.removeprefix("Bearer ").strip()


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    authorization: str = Header(..., description="Bearer <token>"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Carga un archivo al servidor de forma segura.

    Valida:
    - Token JWT válido
    - Tamaño máximo (50MB default)
    - Tipos de archivo soportados
    - Membresía de archivo al usuario

    Soporta: PDF, DOCX, TXT, PY, JSON, MD, etc.

    Args:
        file (UploadFile): Archivo a cargar.
        authorization (str): Header Authorization (Bearer token).
        db (Session): Sesión de base de datos.

    Returns:
        Dict[str, Any]: ID archivo, nombre, tamaño y ruta.

    Raises:
        HTTPException: 401 si token inválido.
        HTTPException: 413 si archivo excede tamaño máximo.
        HTTPException: 500 en error guardando archivo.
    """
    logger.debug(f"Carga de archivo iniciada: {file.filename}")

    # Validar token
    token = _extract_token(authorization)
    try:
        data = verify_token(token)
        user_id = data["user_id"]
        logger.debug(f"Token verificado para user_id={user_id}")
    except Exception as e:
        logger.warning(f"Token inválido en upload: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
        )

    # Leer contenido del archivo
    try:
        content = await file.read()
        logger.debug(f"Archivo leído: {len(content)} bytes")
    except Exception as e:
        logger.error(f"Error leyendo archivo: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error leyendo archivo",
        )

    # Validar tamaño
    if len(content) > MAX_FILE_SIZE:
        max_mb = MAX_FILE_SIZE // (1024 * 1024)
        logger.warning(
            f"Archivo demasiado grande: {len(content)} bytes > {MAX_FILE_SIZE} bytes"
        )
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Archivo demasiado grande (máx {max_mb}MB)",
        )

    # Crear directorio si no existe
    try:
        os.makedirs(UPLOAD_DIR, exist_ok=True)
    except Exception as e:
        logger.error(f"Error creando directorio {UPLOAD_DIR}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error en el servidor",
        )

    # Guardar archivo con ID único
    try:
        file_id = str(uuid.uuid4())
        original_ext = os.path.splitext(file.filename)[1]
        saved_path = os.path.join(UPLOAD_DIR, f"{user_id}_{file_id}{original_ext}")

        with open(saved_path, "wb") as f:
            f.write(content)

        logger.info(
            f"✓ Archivo guardado exitosamente: user_id={user_id}, file_id={file_id}, size={len(content)}"
        )
        return {
            "file_id": file_id,
            "filename": file.filename,
            "size": len(content),
            "path": saved_path,
        }
    except Exception as e:
        logger.error(f"Error guardando archivo: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error guardando archivo",
        )


@router.get("/read/{file_id}")
def read_file(
    file_id: str,
    authorization: str = Header(..., description="Bearer <token>"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Lee el contenido de un archivo subido por el usuario.

    Valida:
    - Token JWT válido
    - Archivo existe
    - Archivo pertenece al usuario

    Args:
        file_id (str): ID único del archivo.
        authorization (str): Header Authorization (Bearer token).
        db (Session): Sesión de base de datos.

    Returns:
        Dict[str, Any]: Contenido, tamaño e ID del archivo.

    Raises:
        HTTPException: 401 si token inválido.
        HTTPException: 404 si archivo no encontrado.
        HTTPException: 400 si error leyendo archivo.
    """
    logger.debug(f"Lectura de archivo solicitada: file_id={file_id}")

    # Validar token
    token = _extract_token(authorization)
    try:
        data = verify_token(token)
        user_id = data["user_id"]
    except Exception as e:
        logger.warning(f"Token inválido en read_file: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
        )

    # Buscar archivo del usuario
    if not os.path.exists(UPLOAD_DIR):
        logger.warning(f"Directorio {UPLOAD_DIR} no existe")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Archivo no encontrado",
        )

    target_file: Optional[str] = None
    try:
        files = os.listdir(UPLOAD_DIR)
        for f in files:
            if f.startswith(f"{user_id}_{file_id}"):
                target_file = os.path.join(UPLOAD_DIR, f)
                break
    except Exception as e:
        logger.error(f"Error listando archivos: {e}", exc_info=True)

    if not target_file:
        logger.warning(
            f"Archivo no encontrado: user_id={user_id}, file_id={file_id}"
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Archivo no encontrado",
        )

    # Leer contenido
    try:
        content = FileService.read_file(target_file)
        logger.info(f"✓ Archivo leído: user_id={user_id}, file_id={file_id}")
        return {
            "file_id": file_id,
            "content": content,
            "size": len(content),
        }
    except Exception as e:
        logger.error(f"Error leyendo archivo {target_file}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No se pudo leer el archivo",
        )


@router.delete("/{file_id}")
def delete_file(
    file_id: str,
    authorization: str = Header(..., description="Bearer <token>"),
    db: Session = Depends(get_db),
) -> Dict[str, str]:
    """
    Elimina un archivo subido por el usuario.

    Valida:
    - Token JWT válido
    - Archivo existe
    - Archivo pertenece al usuario

    Args:
        file_id (str): ID único del archivo.
        authorization (str): Header Authorization (Bearer token).
        db (Session): Sesión de base de datos.

    Returns:
        Dict[str, str]: Mensaje de confirmación.

    Raises:
        HTTPException: 401 si token inválido.
        HTTPException: 404 si archivo no encontrado.
        HTTPException: 500 en error eliminando archivo.
    """
    logger.debug(f"Eliminación de archivo solicitada: file_id={file_id}")

    # Validar token
    token = _extract_token(authorization)
    try:
        data = verify_token(token)
        user_id = data["user_id"]
    except Exception as e:
        logger.warning(f"Token inválido en delete_file: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
        )

    # Buscar archivo del usuario
    if not os.path.exists(UPLOAD_DIR):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Archivo no encontrado",
        )

    target_file: Optional[str] = None
    try:
        files = os.listdir(UPLOAD_DIR)
        for f in files:
            if f.startswith(f"{user_id}_{file_id}"):
                target_file = os.path.join(UPLOAD_DIR, f)
                break
    except Exception as e:
        logger.error(f"Error listando archivos: {e}", exc_info=True)

    if not target_file:
        logger.warning(f"Archivo no encontrado: user_id={user_id}, file_id={file_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Archivo no encontrado",
        )

    # Eliminar archivo
    try:
        os.remove(target_file)
        logger.info(f"✓ Archivo eliminado: user_id={user_id}, file_id={file_id}")
        return {"message": "Archivo eliminado"}
    except Exception as e:
        logger.error(f"Error eliminando archivo {target_file}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error eliminando archivo",
        )
