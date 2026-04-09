"""
Enrutador de autenticación - Registro, Login y gestión de tokens JWT.

Proporciona endpoints para:
- Registro de nuevos usuarios
- Login con credenciales
- Generación de tokens JWT
"""
import logging
from typing import Dict, Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.services.auth_service import hash_password, verify_password, create_token
from app.utils.audit import audit_login

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    """Esquema de solicitud de registro."""

    username: str
    email: EmailStr
    password: str

    class Config:
        """Configuración de Pydantic."""

        json_schema_extra = {
            "example": {
                "username": "juanperez",
                "email": "juan@example.com",
                "password": "MiContraseña123!",
            }
        }


class LoginRequest(BaseModel):
    """Esquema de solicitud de login."""

    username: str
    password: str

    class Config:
        """Configuración de Pydantic."""

        json_schema_extra = {
            "example": {"username": "juanperez", "password": "MiContraseña123!"}
        }


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(body: RegisterRequest, db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Registra un nuevo usuario en el sistema.

    Valida:
    - Username único
    - Email único
    - Email válido
    - Contraseña hasheada con bcrypt

    Args:
        body (RegisterRequest): Datos de registro (username, email, password).
        db (Session): Sesión de base de datos.

    Returns:
        Dict[str, Any]: Mensaje de éxito e ID del usuario creado.

    Raises:
        HTTPException: 400 si username o email ya existen.
    """
    logger.debug(f"Intento de registro: username={body.username}, email={body.email}")

    # Validar que username no exista
    existing_user = db.query(User).filter(User.username == body.username).first()
    if existing_user:
        logger.warning(f"Intento de registro con username duplicado: {body.username}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El username ya está en uso",
        )

    # Validar que email no exista
    existing_email = db.query(User).filter(User.email == body.email).first()
    if existing_email:
        logger.warning(f"Intento de registro con email duplicado: {body.email}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El email ya está registrado",
        )

    # Crear usuario con contraseña hasheada
    try:
        user = User(
            username=body.username,
            email=body.email,
            password=hash_password(body.password),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        logger.info(f"✓ Usuario registrado exitosamente: ID={user.id}, username={user.username}")
        return {"message": "Usuario creado", "user_id": user.id}
    except Exception as e:
        db.rollback()
        logger.error(f"Error durante registro: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error en el servidor",
        )


@router.post("/login")
@audit_login
def login(body: LoginRequest, db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Autentica usuario y retorna token JWT.

    Valida:
    - Usuario existe
    - Contraseña correcta
    - Genera token JWT con expiración

    Args:
        body (LoginRequest): Credenciales (username, password).
        db (Session): Sesión de base de datos.

    Returns:
        Dict[str, Any]: Token JWT e ID del usuario.

    Raises:
        HTTPException: 401 si credenciales son incorrectas.
    """
    logger.debug(f"Intento de login: username={body.username}")

    # Buscar usuario
    user = db.query(User).filter(User.username == body.username).first()
    if not user:
        logger.warning(f"Login fallido: usuario no encontrado - {body.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas",
        )

    # Verificar contraseña
    if not verify_password(body.password, user.password):
        logger.warning(f"Login fallido: contraseña incorrecta - {body.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas",
        )

    # Generar token
    try:
        token = create_token(user.id)
        logger.info(f"✓ Login exitoso: user_id={user.id}, username={user.username}")
        return {"token": token, "user_id": user.id}
    except Exception as e:
        logger.error(f"Error generando token: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error en el servidor",
        )
