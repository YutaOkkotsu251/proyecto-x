import logging
import jwt
from jwt.exceptions import InvalidTokenError
from typing import Dict, Any
from datetime import datetime, timedelta, timezone
from passlib.context import CryptContext
from fastapi import HTTPException, status
from config.settings import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_HOURS

logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain: str) -> str:
    """Devuelve el hash bcrypt de una contraseña en texto plano.
    
    Args:
        plain: Contraseña en texto plano
        
    Returns:
        Hash bcrypt de la contraseña
    """
    if not plain or not plain.strip():
        logger.error("Intento de hashear contraseña vacía")
        raise ValueError("La contraseña no puede estar vacía")
    
    return pwd_context.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    """Compara contraseña plana contra su hash."""
    return pwd_context.verify(plain, hashed)


def create_token(user_id: int) -> str:
    """Genera un JWT con expiración configurada.
    
    Args:
        user_id: ID del usuario
        
    Returns:
        Token JWT
        
    Raises:
        ValueError: Si user_id no es válido o None
        TypeError: Si user_id no es int
    """
    # Validar que user_id no es None
    if user_id is None:
        logger.error("user_id es None")
        raise ValueError("user_id no puede ser None")
    
    # Validar que user_id es positivo
    if user_id <= 0:
        logger.error(f"user_id inválido para token: {user_id}")
        raise ValueError("user_id debe ser un número positivo")
    
    expire = datetime.now(timezone.utc) + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    payload: Dict[str, Any] = {"user_id": user_id, "exp": int(expire.timestamp())}
    token: str = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    logger.debug(f"Token creado para user_id={user_id}, expira en {ACCESS_TOKEN_EXPIRE_HOURS}h")
    return token


def verify_token(token: str) -> Dict[str, Any]:
    """Decodifica y valida el JWT.
    
    Args:
        token: Token JWT a verificar
        
    Returns:
        Payload del token si es válido
        
    Raises:
        HTTPException: 401 Si el token es inválido o expiró
    """
    if not token:
        logger.warning("Intento de verificar token vacío")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token no proporcionado",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        if payload.get("user_id") is None:
            logger.error("Token sin user_id")
            raise ValueError("user_id ausente en el token")
        
        logger.debug(f"Token válido para user_id={payload['user_id']}")
        return payload
    
    except jwt.ExpiredSignatureError as e:
        logger.warning(f"Token expirado: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token ha expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    except (InvalidTokenError, ValueError) as e:
        logger.warning(f"Token inválido: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
            headers={"WWW-Authenticate": "Bearer"},
        )