"""
Modelo de memoria de conversación de la base de datos.

Almacena el historial de mensajes entre usuario y asistente IA.
Permite recuperar contexto de conversaciones previas.
"""
import logging
from datetime import datetime
from typing import Literal

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text
from sqlalchemy.sql import func

from app.db.database import Base

logger = logging.getLogger(__name__)

# Roles válidos en conversaciones
VALID_ROLES = ("user", "assistant", "system")


class Memory(Base):
    """
    Modelo para almacenar mensajes del historial de conversación.

    Atributos:
        id (int): Identificador único del mensaje.
        user_id (int): ID del usuario propietario del mensaje (FK a users.id).
        role (str): Rol del autor - "user", "assistant" o "system".
        content (str): Contenido del mensaje.
        created_at (datetime): Timestamp de creación.

    Índices:
        - user_id (búsquedas rápidas de historial por usuario)

    Comportamiento:
        - Eliminación en cascada si se elimina el usuario
        - Ordenable por fecha para recuperar contexto ordenado
    """

    __tablename__ = "memory"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role = Column(String(20), nullable=False)  # "user" | "assistant" | "system"
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self) -> str:
        """Representación de memoria para logging."""
        return (
            f"<Memory(id={self.id}, user_id={self.user_id}, role={self.role}, "
            f"size={len(self.content)}, created_at={self.created_at})>"
        )
