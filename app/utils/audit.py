import logging
from functools import wraps

# Configuración de logger de auditoría
audit_logger = logging.getLogger("security_audit")
audit_handler = logging.FileHandler("security.log")
audit_formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
audit_handler.setFormatter(audit_formatter)
audit_logger.addHandler(audit_handler)
audit_logger.setLevel(logging.INFO)


def audit_login(func):
    """Decorador para registro de intentos de login."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        username = "unknown"
        if "username" in kwargs:
            username = kwargs["username"]
        elif args:
            first = args[0]
            if isinstance(first, str):
                username = first
            elif hasattr(first, "username"):
                username = getattr(first, "username")

        audit_logger.info("LOGIN attempt username=%s", username)
        try:
            result = func(*args, **kwargs)
            audit_logger.info("LOGIN success username=%s", username)
            return result
        except Exception as e:
            audit_logger.warning("LOGIN failed username=%s error=%s", username, e)
            raise

    return wrapper


def audit_net_action(action_name: str):
    """Decorador para acciones de red"""

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            target = kwargs.get("target") or kwargs.get("ip") or "unknown"
            audit_logger.info("NET action=%s start target=%s", action_name, target)
            try:
                result = func(*args, **kwargs)
                audit_logger.info("NET action=%s success target=%s", action_name, target)
                return result
            except Exception as e:
                audit_logger.warning("NET action=%s fail target=%s error=%s", action_name, target, e)
                raise

        return wrapper

    return decorator
