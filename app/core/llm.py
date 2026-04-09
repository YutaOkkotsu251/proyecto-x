import time
import logging
import ollama
from config.settings import MODEL_NAME

logger = logging.getLogger(__name__)

RETRY_COUNT = 3
RETRY_DELAY = 1.5  # segundos


class LLM:
    """Interfaz con el modelo LLM via Ollama con reintentos automáticos."""

    def generate(self, system_prompt: str, context: list, user_input: str) -> str:
        """Genera una respuesta del modelo con reintentos automáticos.
        
        Args:
            system_prompt: Instrucción del sistema para el modelo
            context: Historial de mensajes anterior
            user_input: Entrada del usuario
            
        Returns:
            Respuesta generada por el LLM
            
        Raises:
            RuntimeError: Si el modelo no puede generar respuesta
        """
        if not user_input.strip():
            logger.error("user_input vacío")
            raise RuntimeError("El texto de usuario está vacío")

        messages = [{"role": "system", "content": system_prompt}]

        for msg in context:
            messages.append({
                "role": msg.role,
                "content": msg.content,
            })

        messages.append({"role": "user", "content": user_input})
        logger.debug(f"Enviando {len(messages)} mensajes al LLM {MODEL_NAME}")

        for attempt in range(1, RETRY_COUNT + 1):
            try:
                logger.debug(f"Intento {attempt}/{RETRY_COUNT} con {MODEL_NAME}")
                response = ollama.chat(model=MODEL_NAME, messages=messages)
                content = response.get("message", {}).get("content")
                
                if not content:
                    logger.error("Respuesta vacía del modelo")
                    raise RuntimeError("Respuesta vacía del modelo Ollama")
                
                logger.info(f"Respuesta generada exitosamente en intento {attempt}")
                return content
                
            except ollama.ResponseError as e:
                logger.warning(f"Error Ollama intento {attempt}: {e}")
                if attempt < RETRY_COUNT:
                    logger.debug(f"Esperando {RETRY_DELAY}s antes del reintento...")
                    time.sleep(RETRY_DELAY)
                    continue
                logger.error(f"Error final del modelo Ollama ({MODEL_NAME}): {e}")
                raise RuntimeError(f"Error del modelo Ollama ({MODEL_NAME}): {e}")
                
            except Exception as e:
                logger.warning(f"Error conexión intento {attempt}: {e}")
                if attempt < RETRY_COUNT:
                    logger.debug(f"Esperando {RETRY_DELAY}s antes del reintento...")
                    time.sleep(RETRY_DELAY)
                    continue
                logger.error(f"No se pudo conectar con Ollama: {e}")
                raise RuntimeError(f"No se pudo conectar con Ollama: {e}")
