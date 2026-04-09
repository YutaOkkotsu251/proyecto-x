import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


class AnalystAgent:
    """Agente analizador de resultados de ejecución."""

    ERROR_KEYWORDS: List[str] = [
        "error", "exception", "traceback", "failed", 
        "fallo", "sintaxis", "no se pudo"
    ]
    WARNING_KEYWORDS: List[str] = [
        "warning", "advertencia", "deprecated", 
        "ningún", "ninguno", "vacío", "incompleto"
    ]

    def run(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Analiza el resultado del executor y devuelve un informe estructurado.
        
        Args:
            result: Resultado del executor con keys: action, output, error, code
            
        Returns:
            Dict con análisis:
                - status: error, warning, ok, empty
                - message: Descripción del análisis
                - action: Acción ejecutada (si aplica)
        """
        if not result:
            logger.warning("Resultado vacío para analizar")
            return {
                "status": "empty",
                "message": "Sin resultado del executor"
            }

        output_str = str(result.get("output", "")).lower().strip()
        error_str = str(result.get("error", "")).lower().strip()
        action = result.get("action")

        logger.debug(f"Analizando resultado: action={action}, has_error={bool(result.get('error'))}")

        # Error explícito detectado
        if result.get("error"):
            msg = f"Se detectó un error: {result['error']}"
            logger.warning(msg)
            return {
                "status": "error",
                "message": msg,
                "action": action,
            }

        # Buscar palabras clave de error
        if any(kw in output_str or kw in error_str for kw in self.ERROR_KEYWORDS):
            msg = "La respuesta contiene indicadores de posible error"
            logger.warning(msg)
            return {
                "status": "warning",
                "message": msg,
                "action": action,
            }

        # Buscar palabras clave de advertencia
        if any(kw in output_str for kw in self.WARNING_KEYWORDS):
            msg = "La respuesta puede estar incompleta o vacía"
            logger.warning(msg)
            return {
                "status": "warning",
                "message": msg,
                "action": action,
            }

        # Resultado exitoso
        logger.info(f"Análisis exitoso: {action}")
        return {
            "status": "ok",
            "message": "Respuesta generada correctamente",
            "action": action,
        }
