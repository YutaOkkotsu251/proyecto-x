"""
Tests para ExecutorAgent.

Verifica funcionalidad del ejecutor de acciones:
- Extracción e validación de sintaxis de código
- Manejo de errores en código
- Acciones de resumen y otras operaciones
"""

import logging
from typing import Dict, Any, Optional, List

import pytest

from app.agents.executor import ExecutorAgent

logger = logging.getLogger(__name__)


class TestExecutorAgent:
    """Suite de tests para ExecutorAgent."""

    @pytest.fixture
    def executor(self) -> ExecutorAgent:
        """
        Fixture que proporciona instancia de ExecutorAgent.

        Returns:
            ExecutorAgent: Agente inicializado para testing.
        """
        logger.info("Inicializando ExecutorAgent para test")
        return ExecutorAgent()

    def test_executor_extract_code_and_validate_syntax(
        self, executor: ExecutorAgent
    ) -> None:
        """
        Test: Extrae y valida código Python.

        Verifica que executor:
        1. Extrae código del markdown
        2. Valida sintaxis
        3. Retorna estructura correcta
        """
        logger.info("Test: extracción y validación de código")

        text = """Aquí tienes el código:\n```python\ndef saludo():\n    print('Hola')\n```"""
        result = executor.run(["generar"], text)

        assert isinstance(result, dict), "Resultado debe ser dict"
        assert result["action"] == "code_generated", f"Acción: {result['action']}"
        assert "def saludo()" in result["output"], f"Código no extraído: {result['output']}"
        assert result["error"] is None, f"No debería haber error: {result['error']}"
        logger.debug(f"✓ Código extraído y validado")

    def test_executor_code_syntax_error(
        self, executor: ExecutorAgent
    ) -> None:
        """
        Test: Detecta error de sintaxis en código.

        Verifica que executor maneja correctamente código malformado.
        """
        logger.info("Test: detección de error de sintaxis")

        # Código con error: falta ':' después de 'falla()'
        text = """```python\ndef falla()\n    print('x')\n```"""
        result = executor.run(["generar"], text)

        assert result["action"] == "code_generated", f"Acción: {result['action']}"
        assert result["output"] is None, f"Output debe ser None, se obtuvo {result['output']}"
        assert result["error"] is not None, f"Se esperaba error: {result['error']}"
        logger.debug(f"✓ Error de sintaxis detectado: {result['error']}")

    def test_executor_resumir_action(self, executor: ExecutorAgent) -> None:
        """
        Test: Maneja acción "resumir".

        Verifica que executor procesa correctamente solicitudes de resumen.
        """
        logger.info("Test: acción resumir")

        text = "Este es un resumen breve."
        result = executor.run(["resumir"], text)

        assert result["action"] == "summary", f"Acción: {result['action']}"
        assert result["output"] == text, f"Resumen: {result['output']}"
        logger.debug(f"✓ Acción resumir ejecutada")

    def test_executor_multiple_actions(self, executor: ExecutorAgent) -> None:
        """
        Test: Maneja múltiples acciones en plan.

        Verifica comportamiento con lista de intenciones.
        """
        logger.info("Test: múltiples acciones")

        text = "Genera código y luego resume"
        result = executor.run(["generar", "resumir"], text)

        assert isinstance(result, dict), "Resultado debe ser dict"
        assert "action" in result, "Falta campo 'action'"
        logger.debug(f"✓ Múltiples acciones manejadas: {result['action']}")

    def test_executor_responder_action(self, executor: ExecutorAgent) -> None:
        """
        Test: Acción por defecto "responder".

        Verifica comportamiento cuando no hay intención específica.
        """
        logger.info("Test: acción responder (defecto)")

        text = "Cuéntame un chiste"
        result = executor.run(["responder"], text)

        assert result["action"] == "respond", f"Acción: {result['action']}"
        logger.debug(f"✓ Acción responder ejecutada")
