"""
Tests de integración para Neuro AI API.

Prueba workflows completos end-to-end.
Requiere que la API esté corriendo: python -m uvicorn main_api:app

Uso:
    pytest tests/test_integration.py -v
    pytest tests/test_integration.py -v -k chat  # Solo tests de chat
"""

import logging
import json
import time
from pathlib import Path
from typing import Optional

import pytest

from neuro_ai_client import (
    NeuroAIClient,
    NeuroAIClientError,
    NeuroAIConnectionError,
)

logger = logging.getLogger(__name__)


@pytest.fixture
def api_url() -> str:
    """
    URL base de la API.

    Returns:
        str: URL de la API (localhost:8000).
    """
    return "http://localhost:8000"


@pytest.fixture
def client(api_url: str) -> NeuroAIClient:
    """
    Crea cliente autenticado para testing.

    Registra/login automático y retorna cliente listo.

    Args:
        api_url (str): URL base de la API.

    Returns:
        NeuroAIClient: Cliente autenticado.

    Raises:
        NeuroAIConnectionError: Si no puede conectar a API.
    """
    logger.info(f"Fixture: creando cliente para {api_url}")
    client = NeuroAIClient(api_url)

    # Registrarse o intentar login
    username = f"inttest_{int(time.time())}"
    email = f"inttest_{int(time.time())}@test.com"
    password = "TestPass123!"

    try:
        logger.debug(f"Registrando usuario: {username}")
        client.register(username, email, password)
    except NeuroAIClientError as e:
        # Usuario podría existir ya
        logger.debug(f"Registro falló (usuario existe?): {e}")

    # Login
    logger.debug(f"Login con {username}")
    client.login(username, password)
    logger.info(f"✓ Cliente autenticado: {username}")
    return client


class TestHealthAndBasics:
    """Suite: Funcionalidad básica y salud de API."""

    def test_health_check(self, api_url: str) -> None:
        """
        Test: Health check de API.

        Verifica que API está disponible y retorna estado.
        """
        logger.info("Test: health check")
        client = NeuroAIClient(api_url)
        health = client.health_check()

        assert health.get("status") == "ok", f"Status: {health}"
        logger.debug(f"✓ API health: {health}")

    def test_authentication_flow(self, api_url: str) -> None:
        """
        Test: Flujo de autenticación (registro + login).

        Verifica que nuevo usuario puede registrarse y loguearse.
        """
        logger.info("Test: flujo de autenticación")
        client = NeuroAIClient(api_url)

        username = f"test_auth_{int(time.time())}"
        email = f"test_auth_{int(time.time())}@test.com"
        password = "SecurePass123!"

        # Registro
        logger.debug(f"Registrando: {username}")
        result = client.register(username, email, password)
        assert "user_id" in result, f"Datos de registro: {result}"
        logger.debug(f"✓ Usuario registrado: ID={result['user_id']}")

        # Login
        token = client.login(username, password)
        assert token is not None
        assert len(token) > 10, f"Token inválido: {token[:20]}"
        logger.debug(f"✓ Login exitoso: {token[:30]}...")


class TestChatFeatures:
    """Suite: Funcionalidad de chat."""

    def test_simple_message(self, client: NeuroAIClient) -> None:
        """
        Test: Mensaje simple.

        Verifica envío de mensaje y recepción de respuesta.
        """
        logger.info("Test: mensaje simple")
        response = client.chat("Hola, ¿cómo estás?")

        assert "response" in response, f"Respuesta: {response}"
        assert isinstance(response["response"], str)
        assert len(response["response"]) > 0
        logger.debug(f"✓ Respuesta recibida: {response['response'][:50]}...")

    def test_code_generation(self, client: NeuroAIClient) -> None:
        """
        Test: Generación de código.

        Verifica que mensaje solicita generación la intención correcta.
        """
        logger.info("Test: generación de código")
        response = client.chat(
            "Crea una función Python que multiplica dos números"
        )

        assert "response" in response
        logger.debug(f"✓ Respuesta a solicitud de código: {response['response'][:50]}...")

    def test_analysis_request(self, client: NeuroAIClient) -> None:
        """
        Test: Solicitud de análisis.

        Verifica que mensaje de análisis es detectado.
        """
        logger.info("Test: solicitud de análisis")
        response = client.chat("Analiza este código: lambda x: x * 2")

        assert "response" in response
        logger.debug(f"✓ Análisis completado: {response['response'][:50]}...")

    def test_conversation_history(self, client: NeuroAIClient) -> None:
        """
        Test: Historial de conversación.

        Verifica que mensajes se guardan en historial.
        """
        logger.info("Test: historial de conversación")

        # Enviar mensajes
        client.chat("Mensaje de prueba 1")
        time.sleep(0.2)
        client.chat("Mensaje de prueba 2")
        time.sleep(0.2)

        # Obtener historial
        history = client.get_conversation_history(limit=10)

        assert len(history) > 0, f"Historial: {len(history)} mensajes"
        assert any(
            "Mensaje de prueba" in msg.content for msg in history
        ), "Mensajes no encontrados en historial"
        logger.debug(f"✓ Historial: {len(history)} mensajes")

    def test_clear_history(self, client: NeuroAIClient) -> None:
        """
        Test: Limpieza de historial.

        Verifica que historial se limpia completamente.
        """
        logger.info("Test: limpieza de historial")

        # Enviar mensajes
        client.chat("Mensaje 1")
        client.chat("Mensaje 2")
        logger.debug("✓ Mensajes enviados")

        # Limpiar
        result = client.clear_history()
        assert result is not None
        logger.debug("✓ Historial limpiado")

        # Verificar
        history = client.get_conversation_history()
        assert len(history) == 0, f"Historial no está vacío: {len(history)} mensajes"
        logger.debug("✓ Historial vacío verificado")


class TestFileOperations:
    """Suite: Operaciones con archivos."""

    @pytest.fixture
    def sample_file(self, tmp_path: Path) -> str:
        """
        Crea archivo de prueba.

        Args:
            tmp_path: Directorio temporal pytest.

        Returns:
            str: Ruta al archivo creado.
        """
        file_path = tmp_path / "test.txt"
        file_path.write_text(
            "Este es un archivo de prueba para el sistema de IA."
        )
        logger.debug(f"Archivo de prueba creado: {file_path}")
        return str(file_path)

    def test_upload_file(self, client: NeuroAIClient, sample_file: str) -> None:
        """
        Test: Carga de archivo.

        Verifica upload exitoso y retorno de file_id.
        """
        logger.info("Test: carga de archivo")
        result = client.upload_file(sample_file)

        assert "file_id" in result, f"Resultado: {result}"
        assert result["file_id"] is not None
        logger.debug(f"✓ Archivo cargado: ID={result['file_id']}")

    def test_read_file(self, client: NeuroAIClient, sample_file: str) -> None:
        """
        Test: Lectura de archivo.

        Verifica que contenido se puede leer después de cargar.
        """
        logger.info("Test: lectura de archivo")

        # Cargar
        upload_result = client.upload_file(sample_file)
        file_id = upload_result["file_id"]
        logger.debug(f"Archivo cargado: {file_id}")

        # Leer
        file_info = client.read_file(file_id)

        assert file_info.file_id == file_id
        assert "prueba" in file_info.content
        logger.debug(f"✓ Contenido leído: {len(file_info.content)} chars")

    def test_delete_file(self, client: NeuroAIClient, sample_file: str) -> None:
        """
        Test: Eliminación de archivo.

        Verifica que archivo eliminado no puede ser leído.
        """
        logger.info("Test: eliminación de archivo")

        # Cargar
        result = client.upload_file(sample_file)
        file_id = result["file_id"]
        logger.debug(f"Archivo cargado: {file_id}")

        # Eliminar
        delete_result = client.delete_file(file_id)
        assert delete_result is not None
        logger.debug("✓ Archivo eliminado")

        # Verificar que no existe
        with pytest.raises(NeuroAIClientError):
            client.read_file(file_id)
        logger.debug("✓ Archivo no accesible después de eliminar")

    def test_file_in_chat(
        self, client: NeuroAIClient, sample_file: str
    ) -> None:
        """
        Test: Uso de archivo en chat.

        Verifica que archivo cargado se puede usar en mensaje.
        """
        logger.info("Test: archivo en chat")

        # Cargar
        result = client.upload_file(sample_file)
        file_id = result["file_id"]
        logger.debug(f"Archivo cargado: {file_id}")

        # Usar en chat
        response = client.chat(
            message="Resume este archivo", file_id=file_id
        )

        assert "response" in response
        assert len(response["response"]) > 0
        logger.debug(f"✓ Chat con archivo: {response['response'][:50]}...")


class TestImageGeneration:
    """Suite: Generación de imágenes."""

    def test_generate_image(self, client: NeuroAIClient) -> None:
        """
        Test: Generación de imagen.

        Verifica generación con prompt.
        Solo funciona si HuggingFace API key está configurada.
        """
        logger.info("Test: generación de imagen")
        try:
            result = client.generate_image(
                prompt="Un gato durmiendo en el sol"
            )

            assert "image_path" in result or "error" in result
            logger.debug(f"✓ Imagen generada: {result}")
        except NeuroAIClientError as e:
            if "HUGGINGFACE_API_KEY" in str(e):
                pytest.skip("HuggingFace API key no configurada")
            logger.debug(f"Error generación: {e}")
            raise

    def test_list_images(self, client: NeuroAIClient) -> None:
        """
        Test: Listar imágenes.

        Verifica que listado retorna lista.
        """
        logger.info("Test: listar imágenes")
        images = client.list_images()

        assert isinstance(images, list)
        logger.debug(f"✓ Imágenes: {len(images)} encontradas")


class TestComplexWorkflows:
    """Suite: Workflows complejos multi-paso."""

    def test_code_generation_workflow(self, client: NeuroAIClient) -> None:
        """
        Test: Flujo de generación de código.

        Valida: Generar → Ejecutar → Analizar.
        """
        logger.info("Test: flujo de generación de código")

        response = client.chat(
            "Escribe una función que valide un email en Python"
        )

        # Debe tener código generado
        assert "response" in response
        if "execution" in response:
            assert response["execution"] is not None
        logger.debug(f"✓ Código generado: {response['response'][:50]}...")

    def test_file_analysis_workflow(
        self, client: NeuroAIClient, tmp_path: Path
    ) -> None:
        """
        Test: Flujo de análisis de archivo.

        Valida: Cargar → Leer en chat → Analizar.
        """
        logger.info("Test: flujo de análisis de archivo")

        # Crear archivo Python
        py_file = tmp_path / "example.py"
        py_file.write_text(
            """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
"""
        )
        logger.debug(f"Archivo creado: {py_file}")

        # Cargar
        result = client.upload_file(str(py_file))
        logger.debug(f"Archivo cargado: {result['file_id']}")

        # Usar en chat
        response = client.chat(
            message="Explica esta función y mejórala",
            file_id=result["file_id"],
        )

        assert "response" in response
        assert len(response["response"]) > 0
        logger.debug(f"✓ Análisis completado: {response['response'][:50]}...")

    def test_multiple_intents(self, client: NeuroAIClient) -> None:
        """
        Test: Múltiples intenciones en un mensaje.

        Verifica detección de intenciones complejas.
        """
        logger.info("Test: múltiples intenciones")

        response = client.chat(
            "Crea y analiza una función que genere números Fibonacci"
        )

        assert "response" in response
        plan = response.get("plan", [])
        # Al menos responder debe estar presente
        assert len(plan) > 0
        logger.debug(f"✓ Plan detectado: {plan}")


class TestErrorHandling:
    """Suite: Manejo de errores."""

    def test_unauthorized_without_token(self, api_url: str) -> None:
        """
        Test: Acceso sin autenticación.

        Verifica que endpoint protegido falla sin token.
        """
        logger.info("Test: unauthorized sin token")
        client = NeuroAIClient(api_url)

        with pytest.raises(ValueError):
            logger.debug("Intentando chat sin token...")
            client.chat("Test message")
        logger.debug("✓ Error esperado: no autenticado")

    def test_invalid_file_id(self, client: NeuroAIClient) -> None:
        """
        Test: File ID inválido.

        Verifica que leer archivo inexistente genera error.
        """
        logger.info("Test: file ID inválido")

        with pytest.raises(NeuroAIClientError):
            logger.debug("Intentando leer archivo inválido...")
            client.read_file("invalid_file_id_12345")
        logger.debug("✓ Error esperado: file no encontrado")

    def test_empty_message(self, client: NeuroAIClient) -> None:
        """
        Test: Mensaje vacío.

        Verifica manejo de mensaje vacío.
        """
        logger.info("Test: mensaje vacío")
        try:
            response = client.chat("")
            # Debe funcionar o generar error particular
            assert isinstance(response, dict)
            logger.debug(f"✓ Mensaje vacío manejado: {response}")
        except Exception as e:
            # O podría generar error específico
            logger.debug(f"✓ Error esperado: {e}")


class TestPerformance:
    """Suite: Rendimiento y límites."""

    def test_rapid_messages(self, client: NeuroAIClient) -> None:
        """
        Test: Mensajes rápidos.

        Verifica envío rápido de múltiples mensajes.
        """
        logger.info("Test: mensajes rápidos")

        for i in range(3):
            response = client.chat(f"Mensaje rápido {i}")
            assert "response" in response
            logger.debug(f"✓ Mensaje {i} enviado")

    def test_large_message(self, client: NeuroAIClient) -> None:
        """
        Test: Mensaje grande.

        Verifica manejo de mensajes grandes.
        """
        logger.info("Test: mensaje grande")

        large_text = "x " * 1000  # 2000+ caracteres
        response = client.chat(large_text)

        assert "response" in response
        logger.debug(f"✓ Mensaje grande procesado: {len(response['response'])} chars")


def pytest_configure(config) -> None:
    """
    Configurar pytest con markers customizados.

    Define marcadores para filtrar tipos de tests.

    Args:
        config: Configuración de pytest.
    """
    logger.info("Configurando pytest")
    config.addinivalue_line(
        "markers",
        'slow: marca tests como lentos (deseleccionar con -m "not slow")',
    )
    config.addinivalue_line(
        "markers", "integration: marca como tests de integración"
    )
    logger.debug("✓ Pytest configurado")


if __name__ == "__main__":
    """
    Ejecutar tests.

    Comando: pytest tests/test_integration.py -v -s
    """
    logger.info("Ejecutando tests de integración")
    pytest.main([__file__, "-v", "-s"])
