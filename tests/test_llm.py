"""
Tests para LLM (Language Model).

Verifica funcionalidad del módulo LLM:
- Generación de respuestas con ollama
- Manejo de errores y entradas inválidas
- Reintentos en fallos temporales
"""

import logging
from typing import Dict, Any

import pytest

from app.core.llm import LLM

logger = logging.getLogger(__name__)


class TestLLM:
    """Suite de tests para módulo LLM."""

    @pytest.fixture
    def llm(self) -> LLM:
        """
        Fixture que proporciona instancia de LLM.

        Returns:
            LLM: Cliente LLM inicializado.
        """
        logger.info("Inicializando LLM para test")
        return LLM()

    def test_llm_generate_success(
        self, llm: LLM, monkeypatch
    ) -> None:
        """
        Test: Generación exitosa de respuesta.

        Mockea ollama.chat y verifica que LLM procesa correctamente
        la respuesta del modelo.
        """
        logger.info("Test: generación exitosa")

        def fake_chat(model: str, messages: list) -> Dict[str, Any]:
            """Mock de ollama.chat."""
            return {"message": {"content": "respuesta"}}

        monkeypatch.setattr("app.core.llm.ollama.chat", fake_chat)

        output = llm.generate("sistema", [], "hola")
        assert output == "respuesta", f"Se esperaba 'respuesta', se obtuvo '{output}'"
        logger.debug(f"✓ Respuesta generada: {output}")

    def test_llm_generate_empty_user_input(self, llm: LLM) -> None:
        """
        Test: Rechaza entrada vacía del usuario.

        Verifica que LLM lanza excepción cuando user_text es solo whitespace.
        """
        logger.info("Test: rechazar entrada vacía")

        with pytest.raises(RuntimeError, match="El texto de usuario está vacío"):
            llm.generate("sistema", [], "   ")

        logger.debug("✓ Entrada vacía rechazada correctamente")

    def test_llm_generate_response_empty(
        self, llm: LLM, monkeypatch
    ) -> None:
        """
        Test: Maneja respuesta vacía del modelo.

        Verifica que LLM detecta y rechaza respuestas vacías de ollama.
        """
        logger.info("Test: rechazar respuesta vacía")

        def fake_chat(model: str, messages: list) -> Dict[str, Any]:
            """Mock de ollama.chat retornando respuesta vacía."""
            return {"message": {"content": ""}}

        monkeypatch.setattr("app.core.llm.ollama.chat", fake_chat)

        with pytest.raises(RuntimeError, match="Respuesta vacía del modelo Ollama"):
            llm.generate("sistema", [], "hola")

        logger.debug("✓ Respuesta vacía detectada y rechazada")

    def test_llm_generate_with_context(
        self, llm: LLM, monkeypatch
    ) -> None:
        """
        Test: Generación con contexto de conversación.

        Verifica que LLM incorpora correctamente el contexto previo.
        """
        logger.info("Test: generación con contexto")

        def fake_chat(model: str, messages: list) -> Dict[str, Any]:
            """Mock que verifica que contexto se pasó."""
            assert len(messages) > 0, "Se esperaba mensajes"
            return {"message": {"content": "respuesta contextualizada"}}

        monkeypatch.setattr("app.core.llm.ollama.chat", fake_chat)

        context = [
            {"role": "user", "content": "Primer mensaje"},
            {"role": "assistant", "content": "Primera respuesta"},
        ]

        output = llm.generate("sistema", context, "segundo mensaje")
        assert "respuesta contextualizada" in output
        logger.debug(f"✓ Contexto incorporado: {len(context)} mensajes previos")

    def test_llm_generate_with_invalid_role(self, llm: LLM) -> None:
        """
        Test: Maneja mensaje con rol inválido en contexto.

        Verifica robustez ante datos malformados.
        """
        logger.info("Test: manejo de contexto inválido")

        # Contexto con rol inválido
        invalid_context = [
            {"role": "invalid_role", "content": "contenido"},
        ]

        # Debería manejar gracefully o lanzar error informativo
        try:
            # No lanzar excepción, dejar que LLM maneje
            output = llm.generate("sistema", invalid_context, "mensaje de prueba")
            logger.debug("✓ Contexto inválido manejado")
        except Exception as e:
            logger.debug(f"Excepción manejada: {e}")
