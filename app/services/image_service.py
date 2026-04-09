import os
import logging
import requests
from typing import Optional
from config.settings import HUGGINGFACE_API_KEY, IMAGE_GENERATION_MODEL

logger = logging.getLogger(__name__)


class ImageService:
    """Servicio para generar imágenes a partir de prompts.
    
    Usa Hugging Face Inference API (Stable Diffusion, etc).
    Sin restricciones: genera cualquier contenido.
    """

    @staticmethod
    def generate(prompt: str, model: str = IMAGE_GENERATION_MODEL) -> Optional[bytes]:
        """Genera imagen a partir de un prompt.
        
        Args:
            prompt: Descripción de la imagen a generar
            model: Modelo de Hugging Face a usar
            
        Returns:
            Bytes de la imagen, o None si falla
            
        Raises:
            RuntimeError: Si falla la generación o API key no configurada
            ValueError: Si el prompt está vacío
        """
        if not prompt or not prompt.strip():
            logger.error("Prompt vacío para generación de imagen")
            raise ValueError("El prompt no puede estar vacío")

        if not HUGGINGFACE_API_KEY:
            logger.error("HUGGINGFACE_API_KEY no configurada")
            raise RuntimeError(
                "HUGGINGFACE_API_KEY no configurada. "
                "Define en env: HUGGINGFACE_API_KEY=tu_token"
            )

        url = f"https://api-inference.huggingface.co/models/{model}"
        headers = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"}
        payload = {"inputs": prompt}

        logger.info(f"Generando imagen con modelo {model}: {prompt[:50]}...")

        try:
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=60
            )

            if response.status_code == 200:
                logger.info(f"Imagen generada exitosamente: {len(response.content)} bytes")
                return response.content
            else:
                error_msg = f"Error Hugging Face: {response.status_code} - {response.text[:200]}"
                logger.error(error_msg)
                raise RuntimeError(error_msg)

        except requests.Timeout:
            logger.error("Timeout generando imagen")
            raise RuntimeError("Timeout: La generación de imagen tardó demasiado")
        except requests.RequestException as e:
            logger.error(f"Error de conexión generando imagen: {e}")
            raise RuntimeError(f"Error de conexión: {e}")

    @staticmethod
    def save_image(image_bytes: bytes, path: str) -> str:
        """Guarda imagen en path y retorna la ruta.
        
        Args:
            image_bytes: Bytes de la imagen
            path: Ruta donde guardar
            
        Returns:
            Ruta del archivo guardado
            
        Raises:
            ValueError: Si image_bytes está vacío
            IOError: Si no se puede escribir el archivo
        """
        if not image_bytes:
            logger.error("Bytes vacíos para guardar imagen")
            raise ValueError("Los bytes de la imagen no pueden estar vacíos")

        try:
            dir_path = os.path.dirname(path)
            if dir_path:
                os.makedirs(dir_path, exist_ok=True)

            with open(path, "wb") as f:
                f.write(image_bytes)

            logger.info(f"Imagen guardada en: {path}")
            return path

        except IOError as e:
            logger.error(f"Error guardando imagen en {path}: {e}")
            raise
