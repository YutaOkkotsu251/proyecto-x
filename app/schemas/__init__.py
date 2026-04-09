"""
Esquemas Pydantic para validación de requests/responses.

Centraliza validaciones y documentación de API.
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any


class UserCreate(BaseModel):
    """Esquema para creación de usuario."""

    username: str = Field(..., min_length=3, max_length=50, description="Nombre de usuario único")
    email: EmailStr = Field(..., description="Email válido")
    password: str = Field(..., min_length=8, description="Contraseña segura")

    class Config:
        json_schema_extra = {
            "example": {
                "username": "juanperez",
                "email": "juan@example.com",
                "password": "MiContraseña123!",
            }
        }


class UserLogin(BaseModel):
    """Esquema para login de usuario."""

    username: str = Field(..., description="Nombre de usuario")
    password: str = Field(..., description="Contraseña")

    class Config:
        json_schema_extra = {
            "example": {"username": "juanperez", "password": "MiContraseña123!"}
        }


class TokenResponse(BaseModel):
    """Respuesta de autenticación."""

    token: str = Field(..., description="JWT token")
    user_id: int = Field(..., description="ID del usuario")


class ChatRequest(BaseModel):
    """Esquema para solicitud de chat."""

    message: str = Field(..., min_length=1, max_length=3000, description="Mensaje del usuario")
    file_id: Optional[str] = Field(None, description="ID de archivo adjunto")

    class Config:
        json_schema_extra = {
            "example": {
                "message": "Analiza este código",
                "file_id": "file_123",
            }
        }


class ChatResponse(BaseModel):
    """Respuesta de chat."""

    response: str = Field(..., description="Respuesta de la IA")
    plan: Optional[List[str]] = Field(None, description="Plan de acciones detectado")


class FileUploadResponse(BaseModel):
    """Respuesta de carga de archivo."""

    file_id: str = Field(..., description="ID único del archivo")
    filename: str = Field(..., description="Nombre original del archivo")
    size: int = Field(..., description="Tamaño en bytes")


class FileReadResponse(BaseModel):
    """Respuesta de lectura de archivo."""

    file_id: str
    content: str
    filename: str
    size: int


class ImageGenerateRequest(BaseModel):
    """Solicitud de generación de imagen."""

    prompt: str = Field(..., min_length=5, max_length=500, description="Descripción de la imagen")

    class Config:
        json_schema_extra = {
            "example": {"prompt": "Un gato durmiendo en el sol"}
        }


class ImageGenerateResponse(BaseModel):
    """Respuesta de generación de imagen."""

    image_path: str = Field(..., description="Ruta de la imagen generada")
    prompt: str = Field(..., description="Prompt usado")


class HealthResponse(BaseModel):
    """Respuesta de health check."""

    status: str = Field(..., description="Estado del servicio")
    version: Optional[str] = Field(None, description="Versión de la aplicación")
    uptime: Optional[str] = Field(None, description="Tiempo de actividad")


class ErrorResponse(BaseModel):
    """Respuesta de error genérica."""

    detail: str = Field(..., description="Descripción del error")
    code: Optional[str] = Field(None, description="Código de error")


class ConversationHistory(BaseModel):
    """Historial de conversación."""

    messages: List[Dict[str, Any]] = Field(..., description="Lista de mensajes")
    total: int = Field(..., description="Total de mensajes")
