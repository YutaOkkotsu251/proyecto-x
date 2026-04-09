"""
Rotación de logs de seguridad.

Configura TimedRotatingFileHandler para security.log.
"""

import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

# Configurar rotación de logs de seguridad
security_logger = logging.getLogger("security_audit")
security_logger.setLevel(logging.INFO)

# Handler con rotación diaria, mantiene 30 días
log_path = Path("security.log")
handler = TimedRotatingFileHandler(
    filename=log_path,
    when="midnight",  # Rotar a medianoche
    interval=1,       # Cada día
    backupCount=30,   # Mantener 30 archivos
    encoding="utf-8"
)

formatter = logging.Formatter(
    "%(asctime)s %(levelname)s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
handler.setFormatter(formatter)
security_logger.addHandler(handler)

# Evitar propagación a root logger
security_logger.propagate = False

print(f"Security logging configurado: {log_path.absolute()}")
