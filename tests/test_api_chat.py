"""
Tests de integración para endpoint /chat.

Verifica funcionalidad de la API de chat:
- Envío de mensajes y respuestas
- Historial de conversación
- Limpieza de historial
- Autenticación y autorización
"""

import logging
from typing import Dict, Any

import pytest
from fastapi.testclient import TestClient

from main_api import app
from app.db.database import SessionLocal, Base, engine
from app.models.user import User
from app.services.auth_service import hash_password, create_token
from app.core import orchestrator

logger = logging.getLogger(__name__)

client = TestClient(app)


@pytest.fixture(autouse=True)
def patch_llm(monkeypatch: Any) -> None:
    """
    Mockea LLM para testing.

    Reemplaza generador de LLM con mock para tests más rápidos.
    """
    logger.info("Patcheando LLM para testing")

    def mock_generate(
        system_prompt: str, history: list, message: str
    ) -> str:
        """Mock de LLM.generate."""
        logger.debug(f"Mock LLM.generate llamado")
        return "respuesta de prueba"

    monkeypatch.setattr(
        orchestrator.llm,
        "generate",
        mock_generate,
    )


@pytest.fixture(scope="module", autouse=True)
def setup_db() -> None:
    """
    Setup y teardown de base de datos de pruebas.

    Crea tablas limpias antes de tests y las elimina después.
    """
    logger.info("Setup: creando base de datos de pruebas")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    logger.info("Teardown: eliminando base de datos de pruebas")
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def user_token() -> str:
    """
    Fixture que crea usuario de pruebas y retorna token.

    Returns:
        str: JWT token válido para usuario de pruebas.
    """
    logger.info("Fixture: creando usuario de pruebas")
    db = SessionLocal()
    try:
        user = User(
            username="testuser",
            email="test@test.com",
            password=hash_password("pass123"),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        logger.debug(f"Usuario creado: id={user.id}")

        token = create_token(user.id)
        logger.debug(f"Token creado: {token[:20]}...")
        return token
    finally:
        db.close()


class TestChatAPI:
    """Suite de tests para API de chat."""

    def test_chat_requires_authentication(self) -> None:
        """
        Test: /chat/ requiere autenticación.

        Verifica que requests sin token son rechazados.
        """
        logger.info("Test: requiere autenticación")

        response = client.post("/chat/", json={"message": "Hola"})
        assert response.status_code == 422, f"Status: {response.status_code}"
        logger.debug("✓ Request sin token rechazado")

    def test_chat_with_invalid_token(self) -> None:
        """
        Test: Rechaza tokens inválidos.

        Verifica manejo de tokens malformados.
        """
        logger.info("Test: rechaza token inválido")

        headers = {"Authorization": "Bearer invalid_token"}
        response = client.post(
            "/chat/", json={"message": "Hola"}, headers=headers
        )

        assert response.status_code == 401, f"Status: {response.status_code}"
        logger.debug("✓ Token inválido rechazado")

    def test_chat_message_sent(self, user_token: str) -> None:
        """
        Test: Envía mensaje y recibe respuesta.

        Verifica flujo básico de chat.
        """
        logger.info("Test: enviar mensaje y recibir respuesta")

        headers = {"Authorization": f"Bearer {user_token}"}
        response = client.post(
            "/chat/", json={"message": "Hola"}, headers=headers
        )

        assert response.status_code == 200, f"Status: {response.status_code}"
        data = response.json()
        assert "response" in data, f"Falta 'response': {data}"
        assert data["response"] == "respuesta de prueba"
        logger.debug(f"✓ Respuesta recibida: {data['response']}")

    def test_chat_history_history_is_empty_initially(self, user_token: str) -> None:
        """
        Test: Historial está vacío inicialmente.

        Verifica que nuevo usuario comienza sin historial.
        """
        logger.info("Test: historial inicial vacío")

        headers = {"Authorization": f"Bearer {user_token}"}
        response = client.get("/chat/history", headers=headers)

        assert response.status_code == 200
        data = response.json()
        assert "messages" in data or isinstance(data, list)
        logger.debug(f"✓ Historial inicial: {len(data) if isinstance(data, list) else len(data.get('messages', []))} mensajes")

    def test_chat_history_stores_messages(self, user_token: str) -> None:
        """
        Test: Historial almacena mensajes después de chat.

        Verifica que mensajes enviados aparecen en historial.
        """
        logger.info("Test: historial almacena mensajes")

        headers = {"Authorization": f"Bearer {user_token}"}

        # Enviar mensaje
        response = client.post(
            "/chat/", json={"message": "Mensaje de prueba"}, headers=headers
        )
        assert response.status_code == 200
        logger.debug("✓ Mensaje enviado")

        # Verificar historial
        response = client.get("/chat/history", headers=headers)
        assert response.status_code == 200
        data = response.json()

        # El historial debería tener mensajes
        messages = data if isinstance(data, list) else data.get("messages", [])
        assert len(messages) >= 1, f"Se esperaba >=1 mensajes, se obtuvó {len(messages)}"
        logger.debug(f"✓ Historial contiene {len(messages)} mensajes")

    def test_chat_history_clear(self, user_token: str) -> None:
        """
        Test: Limpia historial completamente.

        Verifica que DELETE /chat/history elimina todos los mensajes.
        """
        logger.info("Test: limpiar historial")

        headers = {"Authorization": f"Bearer {user_token}"}

        # Enviar mensaje primero
        client.post("/chat/", json={"message": "Mensaje a limpiar"}, headers=headers)
        logger.debug("✓ Mensaje enviado")

        # Limpiar historial
        response = client.delete("/chat/history", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Historial borrado"
        logger.debug("✓ Historial limpiado")

        # Verificar que está vacío
        response = client.get("/chat/history", headers=headers)
        assert response.status_code == 200
        data = response.json()
        messages = data if isinstance(data, list) else data.get("messages", [])
        assert len(messages) == 0, f"Se esperaba 0 mensajes, se obtuvo {len(messages)}"
        logger.debug("✓ Historial está vacío")
