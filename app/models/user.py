"""
Modelo de usuario de la base de datos.

Representa un usuario registrado en el sistema con autenticación.
Contiene información de perfil y timestamps.
"""
import logging
from datetime import datetime
from typing import Optional

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func

from app.db.database import Base

logger = logging.getLogger(__name__)


class User(Base):
    """
    Modelo de usuario en la base de datos.

    Atributos:
        id (int): Identificador único del usuario.
        username (str): Nombre de usuario único para login.
        email (str): Email único del usuario.
        password (str): Contraseña en hash bcrypt (NO texto plano).
        created_at (datetime): Timestamp de creación.
        updated_at (datetime): Timestamp de última actualización.

    Índices:
        - username (búsquedas rápidas de login)
        - email (verificación de duplicados)
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    password = Column(String, nullable=False)  # almacena hash bcrypt
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self) -> str:
        """Representación del usuario para logging."""
        return f"<User(id={self.id}, username={self.username}, email={self.email})>"
