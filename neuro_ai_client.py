"""
Neuro AI Python Client Library.

Simple HTTP client to interact with Neuro AI API.
Proporciona métodos para autenticación, chat, archivos e imágenes.

Uso:
    from neuro_ai_client import NeuroAIClient

    client = NeuroAIClient("http://localhost:8000")
    client.login("usuario", "contraseña")
    response = client.chat("¿Cuál es tu nombre?")
"""

import json
import logging
from typing import Optional, Dict, List, Any
from dataclasses import dataclass
from pathlib import Path

import requests
from requests.exceptions import RequestException, Timeout, ConnectionError

logger = logging.getLogger(__name__)


@dataclass
class Message:
    """Mensaje de chat."""

    role: str
    content: str
    timestamp: float


@dataclass
class FileInfo:
    """Información de archivo."""

    file_id: str
    filename: str
    content: str


class NeuroAIClientError(Exception):
    """Excepción base del cliente."""

    pass


class NeuroAIAuthError(NeuroAIClientError):
    """Error de autenticación."""

    pass


class NeuroAIConnectionError(NeuroAIClientError):
    """Error de conexión."""

    pass


class NeuroAIClient:
    """Cliente Python oficial para API de Neuro AI."""

    DEFAULT_TIMEOUT = 30  # segundos
    RETRY_ATTEMPTS = 3

    def __init__(
        self,
        api_url: str = "http://localhost:8000",
        token: Optional[str] = None,
        timeout: int = DEFAULT_TIMEOUT,
    ):
        """
        Inicializa el cliente.

        Args:
            api_url (str): URL base de la API (ej: http://localhost:8000).
            token (str, optional): Token JWT para autenticación.
            timeout (int): Timeout para requests en segundos.

        Raises:
            ValueError: Si api_url es inválida.
        """
        if not api_url:
            raise ValueError("api_url no puede estar vacío")

        self.api_url = api_url.rstrip("/")
        self.token = token
        self.timeout = timeout
        self.session = requests.Session()
        self._update_headers()
        logger.info(f"Cliente inicializado para {self.api_url}")

    def _update_headers(self) -> None:
        """Actualiza headers de sessionn con token JWT."""
        self.session.headers.update(
            {
                "Content-Type": "application/json",
                "User-Agent": "NeuroAIClient/1.0",
            }
        )
        if self.token:
            self.session.headers.update({"Authorization": f"Bearer {self.token}"})
            logger.debug("Headers actualizados con token")

    def _request(
        self, method: str, endpoint: str, **kwargs
    ) -> Dict[str, Any]:
        """
        Realiza una solicitud HTTP a la API.

        Args:
            method (str): Método HTTP (GET, POST, DELETE, etc.).
            endpoint (str): Endpoint de la API (/chat, /files/upload, etc.).
            **kwargs: Argumentos adicionales para requests.

        Returns:
            Dict[str, Any]: Respuesta JSON de la API.

        Raises:
            NeuroAIConnectionError: Si hay error de conexión.
            NeuroAIAuthError: Si hay error de autenticación.
            NeuroAIClientError: Para otros errores de API.
        """
        url = f"{self.api_url}{endpoint}"
        logger.debug(f"{method} {endpoint}")

        try:
            response = self.session.request(
                method, url, timeout=self.timeout, **kwargs
            )

            # Verificar estado de respuesta
            if response.status_code == 401:
                logger.error(f"Autenticación fallida: {response.status_code}")
                raise NeuroAIAuthError("Token inválido o expirado")

            if response.status_code >= 400:
                error_detail = response.text
                try:
                    error_json = response.json()
                    error_detail = error_json.get("detail", response.text)
                except:
                    pass
                logger.error(f"Error API: {response.status_code} - {error_detail}")
                raise NeuroAIClientError(
                    f"API Error {response.status_code}: {error_detail}"
                )

            # Retorna JSON o diccionario vacío
            return response.json() if response.text else {}

        except Timeout:
            logger.error(f"Request timeout después de {self.timeout}s")
            raise NeuroAIConnectionError(
                f"Timeout: API no respondió en {self.timeout}s"
            )
        except ConnectionError as e:
            logger.error(f"Error de conexión: {e}")
            raise NeuroAIConnectionError(f"No se pudo conectar a {self.api_url}")
        except RequestException as e:
            logger.error(f"Error en request: {e}", exc_info=True)
            raise NeuroAIClientError(f"Error en request: {e}")

    # ============ Autenticación ============

    def register(
        self, username: str, email: str, password: str
    ) -> Dict[str, Any]:
        """
        Registra un nuevo usuario.

        Args:
            username (str): Nombre de usuario único.
            email (str): Email válido.
            password (str): Contraseña.

        Returns:
            Dict[str, Any]: Datos del usuario creado.

        Raises:
            NeuroAIClientError: Si el registro falla.
        """
        if not username or not email or not password:
            raise ValueError("username, email y password son requeridos")

        logger.info(f"Registrando usuario: {username}")
        data = {"username": username, "email": email, "password": password}

        try:
            result = self._request("POST", "/auth/register", json=data)
            logger.info(f"✓ Usuario registrado: {username}")
            return result
        except NeuroAIClientError as e:
            logger.error(f"Error en registro: {e}")
            raise

    def login(self, username: str, password: str) -> str:
        """
        Autentica usuario y retorna token JWT.

        Args:
            username (str): Nombre de usuario.
            password (str): Contraseña.

        Returns:
            str: Token JWT para uso en requests posteriores.

        Raises:
            NeuroAIAuthError: Si las credenciales son incorrectas.
        """
        if not username or not password:
            raise ValueError("username y password son requeridos")

        logger.info(f"Login: {username}")
        data = {"username": username, "password": password}

        try:
            response = self._request("POST", "/auth/login", json=data)
            self.token = response.get("token")
            self._update_headers()
            logger.info(f"✓ Login exitoso: {username}")
            return self.token
        except NeuroAIClientError as e:
            logger.error(f"Login fallido: {e}")
            raise

    # ============ Chat ============

    def chat(
        self, message: str, file_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Envía un mensaje al asistente IA.

        Args:
            message (str): Mensaje del usuario.
            file_id (str, optional): ID de archivo para incluir como contexto.

        Returns:
            Dict[str, Any]: Respuesta completa con plan, ejecución, análisis.

        Raises:
            ValueError: Si no está autenticado.
            NeuroAIClientError: Si hay error en la API.
        """
        if not self.token:
            raise ValueError("No autenticado. Llama a login() primero")

        if not message:
            raise ValueError("message no puede estar vacío")

        logger.debug(f"Chat: {message[:50]}...")
        data = {"message": message}
        if file_id:
            data["file_id"] = file_id

        return self._request("POST", "/chat/", json=data)

    def get_conversation_history(self, limit: int = 20) -> List[Message]:
        """
        Obtiene el historial de conversación.

        Args:
            limit (int): Cantidad máxima de mensajes.

        Returns:
            List[Message]: Lista de mensajes previos.

        Raises:
            ValueError: Si no está autenticado.
        """
        if not self.token:
            raise ValueError("No autenticado. Llama a login() primero")

        logger.debug(f"Obteniendo historial (limit={limit})")
        params = {"limit": limit}
        data = self._request("GET", "/chat/history", params=params)

        return [
            Message(
                role=msg.get("role"),
                content=msg.get("content"),
                timestamp=msg.get("timestamp"),
            )
            for msg in data.get("messages", [])
        ]

    def clear_history(self) -> Dict[str, str]:
        """
        Limpia el historial de conversación.

        Returns:
            Dict[str, str]: Mensaje de confirmación.

        Raises:
            ValueError: Si no está autenticado.
        """
        if not self.token:
            raise ValueError("No autenticado. Llama a login() primero")

        logger.info("Limpiando historial")
        return self._request("DELETE", "/chat/history")

    # ============ Operaciones con Archivos ============

    def upload_file(self, file_path: str) -> Dict[str, Any]:
        """
        Carga un archivo al servidor.

        Args:
            file_path (str): Ruta al archivo local.

        Returns:
            Dict[str, Any]: Metadatos del archivo (file_id, nombre, tamaño).

        Raises:
            ValueError: Si no está autenticado o archivo no existe.
            NeuroAIClientError: Si hay error en la carga.
        """
        if not self.token:
            raise ValueError("No autenticado. Llama a login() primero")

        file_path = Path(file_path)
        if not file_path.exists():
            raise ValueError(f"Archivo no encontrado: {file_path}")

        logger.info(f"Cargando archivo: {file_path.name}")

        try:
            with open(file_path, "rb") as f:
                files = {"file": f}
                headers = {"Authorization": f"Bearer {self.token}"}
                url = f"{self.api_url}/files/upload"

                response = requests.post(
                    url, files=files, headers=headers, timeout=self.timeout
                )

                if response.status_code == 401:
                    raise NeuroAIAuthError("Token inválido")

                response.raise_for_status()
                result = response.json()
                logger.info(f"✓ Archivo cargado: {file_path.name}")
                return result

        except requests.exceptions.RequestException as e:
            logger.error(f"Error cargando archivo: {e}")
            raise NeuroAIClientError(f"Error cargando archivo: {e}")

    def read_file(self, file_id: str) -> FileInfo:
        """
        Lee el contenido de un archivo cargado.

        Args:
            file_id (str): ID del archivo (devuelto por upload_file).

        Returns:
            FileInfo: Objeto con contenido del archivo.

        Raises:
            ValueError: Si no está autenticado.
            NeuroAIClientError: Si hay error leyendo archivo.
        """
        if not self.token:
            raise ValueError("No autenticado. Llama a login() primero")

        if not file_id:
            raise ValueError("file_id no puede estar vacío")

        logger.debug(f"Leyendo archivo: {file_id}")
        data = self._request("GET", f"/files/read/{file_id}")

        return FileInfo(
            file_id=file_id,
            filename=data.get("filename", "unknown"),
            content=data.get("content", ""),
        )

    def delete_file(self, file_id: str) -> Dict[str, str]:
        """
        Elimina un archivo.

        Args:
            file_id (str): ID del archivo.

        Returns:
            Dict[str, str]: Mensaje de confirmación.

        Raises:
            ValueError: Si no está autenticado.
        """
        if not self.token:
            raise ValueError("No autenticado. Llama a login() primero")

        if not file_id:
            raise ValueError("file_id no puede estar vacío")

        logger.info(f"Eliminando archivo: {file_id}")
        return self._request("DELETE", f"/files/{file_id}")

    # ============ Generación de Imágenes ============

    def generate_image(
        self, prompt: str, model: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Genera una imagen a partir de un prompt de texto.

        Args:
            prompt (str): Descripción de la imagen.
            model (str, optional): Modelo de generación.

        Returns:
            Dict[str, Any]: Metadatos de imagen (image_id, ruta, etc).

        Raises:
            ValueError: Si no está autenticado o prompt vacío.
            NeuroAIClientError: Si hay error generando imagen.
        """
        if not self.token:
            raise ValueError("No autenticado. Llama a login() primero")

        if not prompt:
            raise ValueError("prompt no puede estar vacío")

        logger.info(f"Generando imagen: {prompt[:30]}...")
        data = {"prompt": prompt}
        if model:
            data["model"] = model

        return self._request("POST", "/images/generate", json=data)

    def list_images(self) -> List[Dict[str, Any]]:
        """
        Lista todas las imágenes generadas por el usuario.

        Returns:
            List[Dict]: Lista de metadatos de imágenes.

        Raises:
            ValueError: Si no está autenticado.
        """
        if not self.token:
            raise ValueError("No autenticado. Llama a login() primero")

        logger.debug("Listando imágenes")
        data = self._request("GET", "/images/list")
        return data.get("images", [])

    # ============ Salud y Estado ============

    def health_check(self) -> Dict[str, Any]:
        """
        Verifica que la API esté disponible y funcionando.

        Returns:
            Dict[str, Any]: Status y versión de la API.

        Raises:
            NeuroAIConnectionError: Si API no está disponible.
        """
        logger.debug("Health check")
        return self._request("GET", "/health")


# ============ Funciones de Conveniencia ============


def create_client(
    api_url: str = "http://localhost:8000",
    token: Optional[str] = None,
) -> NeuroAIClient:
    """
    Crea e inicializa un cliente.

    Args:
        api_url (str): URL base de la API.
        token (str, optional): Token JWT si ya existe.

    Returns:
        NeuroAIClient: Cliente configurado.
    """
    return NeuroAIClient(api_url, token)


def quick_login(
    api_url: str = "http://localhost:8000",
    username: str = "admin",
    password: str = "admin",
) -> NeuroAIClient:
    """
    Crea cliente y realiza login automático.

    Útil para testing y scripts rápidos.

    Args:
        api_url (str): URL base de la API.
        username (str): Nombre de usuario.
        password (str): Contraseña.

    Returns:
        NeuroAIClient: Cliente autenticado y listo para usar.

    Raises:
        NeuroAIAuthError: Si login falla.
    """
    client = NeuroAIClient(api_url)
    client.login(username, password)
    return client


def quick_login(api_url: str, username: str, password: str) -> NeuroAIClient:
    """Quick login and return authenticated client"""
    client = NeuroAIClient(api_url)
    client.login(username, password)
    return client


if __name__ == "__main__":
    # Example usage
    client = NeuroAIClient("http://localhost:8000")
    
    # Health check
    print("Health check:", client.health_check())
    
    # Register
    try:
        client.register("demo", "demo@test.com", "pass123")
        print("Registered successfully")
    except:
        print("User already exists")
    
    # Login
    token = client.login("demo", "pass123")
    print(f"Logged in with token: {token[:20]}...")
    
    # Chat
    response = client.chat("Hola, ¿puedes ayudarme a crear una función Python?")
    print(f"\nResponse: {response['response'][:100]}...")
    print(f"Plan: {response['plan']}")
    
    # Upload and read file
    # file_info = client.upload_file("document.pdf")
    # print(f"File uploaded: {file_info['file_id']}")
    # content = client.read_file(file_info['file_id'])
    # print(f"Content preview: {content.content[:100]}...")
    
    # Generate image
    # image = client.generate_image("Un gato cosmico en el espacio")
    # print(f"Image generated: {image['image_path']}")
