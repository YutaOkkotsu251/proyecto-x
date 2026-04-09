import logging
from typing import List
from sqlalchemy.orm import Session
from app.models.memory import Memory

logger = logging.getLogger(__name__)


class MemoryService:
    """Servicio de gestión de historial de conversaón del usuario."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, user_id: int, role: str, content: str) -> None:
        """Persiste un mensaje en la base de datos.
        
        Args:
            user_id: ID del usuario
            role: Rol (user/assistant)
            content: Contenido del mensaje
            
        Raises:
            ValueError: Si los datos no son válidos
        """
        if not user_id or user_id <= 0:
            logger.error(f"user_id inválido: {user_id}")
            raise ValueError("user_id debe ser un número positivo")
        
        if not role or role not in ("user", "assistant"):
            logger.error(f"role inválido: {role}")
            raise ValueError("role debe ser 'user' o 'assistant'")
        
        if not content or not content.strip():
            logger.warning(f"Contenido vacío para user_id={user_id}")
            raise ValueError("El contenido no puede estar vacío")
        
        try:
            memory = Memory(user_id=user_id, role=role, content=content)
            self.db.add(memory)
            self.db.commit()
            logger.debug(f"Mensaje guardado: user_id={user_id}, role={role}")
        except Exception as e:
            logger.error(f"Error guardando mensaje: {e}")
            self.db.rollback()
            raise

    def get_context(self, user_id: int, limit: int = 20) -> List[Memory]:
        """Devuelve los últimos mensajes del usuario.
        
        Args:
            user_id: ID del usuario
            limit: Número máximo de mensajes
            
        Returns:
            Lista de mensajes ordenados de más antiguo a más reciente
            
        Raises:
            ValueError: Si los parámetros no son válidos
        """
        if not user_id or user_id <= 0:
            logger.error(f"user_id inválido: {user_id}")
            raise ValueError("user_id debe ser un número positivo")
        
        if limit <= 0:
            logger.error(f"limit inválido: {limit}")
            raise ValueError("limit debe ser mayor a 0")
        
        try:
            messages = (
                self.db.query(Memory)
                .filter(Memory.user_id == user_id)
                .order_by(Memory.created_at.asc())
                .limit(limit)
                .all()
            )
            logger.debug(f"Recuperados {len(messages)} mensajes para user_id={user_id}")
            return messages
        except Exception as e:
            logger.error(f"Error recuperando contexto: {e}")
            raise

    def clear(self, user_id: int) -> None:
        """Elimina todo el historial de un usuario.
        
        Args:
            user_id: ID del usuario
            
        Raises:
            ValueError: Si user_id no es válido
        """
        if not user_id or user_id <= 0:
            logger.error(f"user_id inválido: {user_id}")
            raise ValueError("user_id debe ser un número positivo")
        
        try:
            count = self.db.query(Memory).filter(Memory.user_id == user_id).delete()
            self.db.commit()
            logger.info(f"Historial limpiado: user_id={user_id}, {count} mensajes eliminados")
        except Exception as e:
            logger.error(f"Error limpiando historial: {e}")
            self.db.rollback()
            raise
