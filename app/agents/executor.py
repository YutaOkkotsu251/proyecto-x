import re
import ast
import logging
from typing import Optional, Tuple, Dict, Any, List

logger = logging.getLogger(__name__)


class ExecutorAgent:
    """Agente ejecutor de acciones basadas en el plan del planner."""

    def run(self, plan: List[str], response: str) -> Dict[str, Any]:
        """Ejecuta acciones según el plan derivado.
        
        Args:
            plan: Lista de intenciones/acciones a ejecutar
            response: Respuesta del LLM
            
        Returns:
            Dict con:
                - action: Tipo de acción ejecutada
                - output: Resultado de la acción
                - error: Mensaje de error si aplica
                - code: Código extraído si aplica
        """
        if not plan:
            logger.warning("Plan vacío recibido")
            return {"action": "response", "output": response, "error": None, "code": None}

        result: Dict[str, Any] = {"action": None, "output": None, "error": None, "code": None}

        if "generar" in plan:
            logger.debug("Ejecutando acción: code_generation")
            code_block = self._extract_code(response)
            if code_block:
                valid, error = self._validate_syntax(code_block)
                result["action"] = "code_generated"
                result["code"] = code_block
                result["output"] = code_block if valid else None
                result["error"] = error
                logger.info(f"Código extraído: {len(code_block)} caracteres, válido={valid}")
            else:
                result["action"] = "text_response"
                result["output"] = response
                logger.debug("No se encontró código en la respuesta")

        elif "leer" in plan or "archivo" in plan:
            logger.debug("Ejecutando acción: file_read")
            result["action"] = "file_read"
            result["output"] = response

        elif "imagen" in plan:
            logger.debug("Ejecutando acción: image_generation")
            result["action"] = "image_generation"
            result["output"] = response

        elif "analizar" in plan:
            logger.debug("Ejecutando acción: analysis")
            result["action"] = "analysis"
            result["output"] = response

        elif "resumir" in plan:
            logger.debug("Ejecutando acción: summary")
            result["action"] = "summary"
            result["output"] = response

        else:
            logger.debug("Ejecutando acción por defecto: response")
            result["action"] = "response"
            result["output"] = response

        return result

    def _extract_code(self, text: str) -> Optional[str]:
        """Extrae código de bloques markdown.
        
        Soporta múltiples lenguajes:
        python, java, javascript, typescript, c, cpp, rust, go, ruby, php
        
        Args:
            text: Texto a analizar
            
        Returns:
            Código extraído o None
        """
        if not text or not text.strip():
            logger.debug("Texto vacío para extracción de código")
            return None

        patterns = [
            r"```(?:python|py)?\n(.*?)```",
            r"```(?:java|js|javascript|ts|typescript|c|cpp|rust|go|rb|php)\n(.*?)```",
            r"`{3}(?:python|py|java|js|c|cpp)?\n(.*?)`{3}",
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
            if match:
                code = match.group(1).strip()
                if code:
                    logger.debug(f"Código extraído de bloque markdown: {len(code)} chars")
                    return code

        # Fallback: verificar palabras clave de código
        code_keywords = ["def ", "class ", "import ", "function ", "async ", "fn ", "public "]
        if any(keyword in text for keyword in code_keywords):
            logger.debug("Fallback: detectado como código por palabras clave")
            return text.strip()

        logger.debug("No se encontró código en el texto")
        return None

    def _validate_syntax(self, code: str) -> Tuple[bool, Optional[str]]:
        """Valida sintaxis del código.
        
        Para Python: Validación estricta usando AST.
        Para otros: Se asume validez o se retorna warning.
        
        Args:
            code: Código a validar
            
        Returns:
            Tuple (es_válido, mensaje_error_o_none)
        """
        if not code or not code.strip():
            logger.warning("Código vacío para validar")
            return False, "Código vacío"

        try:
            ast.parse(code)
            logger.debug("Sintaxis Python válida")
            return True, None
        except SyntaxError as e:
            error_msg = f"Error de sintaxis: línea {e.lineno}: {e.msg}"
            logger.warning(f"Validación Python falló: {error_msg}")
            return False, error_msg
        except Exception as e:
            # Si no es Python, asumimos validez
            logger.debug(f"No es Python (o error parsing): {e}. Asumiendo validez.")
            return True, None
