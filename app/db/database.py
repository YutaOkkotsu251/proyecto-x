"""
Configuración de base de datos SQLAlchemy.

Proporciona:
- Motor de base de datos con pool de conexiones y validación previo-ping
- Session factory para transacciones
- Clase declarativa base para modelos ORM
- Dependency de FastAPI para inyección de sesión
"""
import logging
from typing import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import NullPool

from config.settings import DATABASE_URL

logger = logging.getLogger(__name__)

# Crear motor con validación de conexión
try:
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
        pool_pre_ping=True,  # Valida conexión antes de usar
        echo=False,  # Cambiar a True para debug SQL
    )
    logger.info(f"Motor de base de datos inicializado: {DATABASE_URL}")
except Exception as e:
    logger.error(f"Error creando motor de base de datos: {e}", exc_info=True)
    raise

# Session factory
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)

# Clase base para modelos
Base = declarative_base()


def get_db() -> Generator:
    """
    Dependency de FastAPI que proporciona sesión de base de datos.

    Garantiza cierre automático de sesión después de uso.
    Proporciona transacciones ACID.

    Yields:
        Generator: Sesión de base de datos

    Example:
        @app.get("/users")
        def get_users(db: Session = Depends(get_db)):
            return db.query(User).all()
    """
    db = SessionLocal()
    try:
        logger.debug("Sesión de BD abierta")
        yield db
    except Exception as e:
        logger.error(f"Error en sesión de BD: {e}", exc_info=True)
        db.rollback()
        raise
    finally:
        db.close()
        logger.debug("Sesión de BD cerrada")
