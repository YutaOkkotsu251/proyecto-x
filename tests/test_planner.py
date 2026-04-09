"""
Tests para PlannerAgent.

Verifica detección de intenciones (intent recognition) del agente planner.
Casos: respuesta por defecto, análisis, generación de código.
"""

import logging
import pytest

from app.agents.planner import PlannerAgent

logger = logging.getLogger(__name__)


class TestPlannerAgent:
    """Suite de tests para PlannerAgent."""

    @pytest.fixture
    def planner(self) -> PlannerAgent:
        """
        Fixture que proporciona una instancia de PlannerAgent.

        Returns:
            PlannerAgent: Agente inicializado para testing.
        """
        logger.info("Inicializando PlannerAgent para test")
        return PlannerAgent()

    def test_planner_fallback_responder(self, planner: PlannerAgent) -> None:
        """
        Test: Mensaje vacío devuelve acción "responder" (fallback).

        Verifica que el planner maneja entrada vacía con comportamiento
        por defecto (respuesta de asistente).
        """
        logger.info("Test: fallback a responder con entrada vacía")
        result = planner.run("")
        assert result == ["responder"], f"Se esperaba ['responder'], se obtuvo {result}"
        logger.debug(f"✓ Fallback correcto: {result}")

    def test_planner_detects_analizar_intent(self, planner: PlannerAgent) -> None:
        """
        Test: Detecta intención "analizar" en prompts de análisis.

        Verifica que frases que solicitan análisis detectan la intención correcta.
        """
        prompt = "Por favor analiza este documento y dame un resumen"
        logger.info(f"Test: detectar 'analizar' en: {prompt[:50]}...")

        output = planner.run(prompt)
        assert "analizar" in output, f"'analizar' no detectado en {output}"
        assert "responder" in output, f"'responder' no está en {output}"
        logger.debug(f"✓ Intenciones detectadas: {output}")

    def test_planner_detects_generar_intent(self, planner: PlannerAgent) -> None:
        """
        Test: Detecta intención "generar" en prompts de código.

        Verifica que solicitudes de generación de código detectan
        la intención "generar".
        """
        prompt = "Genera un script Python que imprima 'hola'"
        logger.info(f"Test: detectar 'generar' en: {prompt[:50]}...")

        output = planner.run(prompt)
        assert "generar" in output, f"'generar' no detectado en {output}"
        assert "responder" in output, f"'responder' no está en {output}"
        logger.debug(f"✓ Intenciones detectadas: {output}")

    def test_planner_detects_multiple_intents(self, planner: PlannerAgent) -> None:
        """
        Test: Detecta múltiples intenciones en prompts complejos.

        Verifica que mensajes con múltiples intenciones se detectan correctamente.
        """
        prompt = "Analiza mi código y genera una versión mejorada"
        logger.info(f"Test: detectar múltiples intenciones en: {prompt[:50]}...")

        output = planner.run(prompt)
        assert isinstance(output, list), "El resultado debe ser una lista"
        assert len(output) >= 2, f"Se esperaba >=2 intenciones, se obtuvo {output}"
        logger.debug(f"✓ Múltiples intenciones detectadas: {output}")
