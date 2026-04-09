"""
Script de demostración de características de Neuro AI 2.0.

Demuestra:
- Lectura de archivos
- Generación de imágenes
- Orquestación con agentes

Uso:
    python demo.py
"""

import logging
import sys
from pathlib import Path

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


def demo_file_service() -> None:
    """Demuestra lectura de archivos con FileService."""
    logger.info("=" * 60)
    logger.info("DEMO 1: Lectura de Archivos")
    logger.info("=" * 60)

    from app.services.file_service import FileService

    # Crear archivo de ejemplo
    ejemplo_file = Path("ejemplo.txt")
    if not ejemplo_file.exists():
        logger.info(f"Creando archivo de ejemplo: {ejemplo_file}")
        ejemplo_file.write_text(
            "Este es un archivo de prueba.\n"
            "Contiene texto de ejemplo para demostración.\n"
            "Puede ser leído por FileService.\n"
        )

    try:
        content = FileService.read_file(str(ejemplo_file))
        logger.info(f"✓ Contenido del archivo leído ({len(content)} chars):")
        print(f"  {content[:100]}...")
    except Exception as e:
        logger.error(f"Error leyendo archivo: {e}", exc_info=True)
    finally:
        if ejemplo_file.exists():
            ejemplo_file.unlink()
            logger.debug("Archivo de ejemplo eliminado")


def demo_image_generation() -> None:
    """Demuestra generación de imágenes con ImageService."""
    logger.info("\n" + "=" * 60)
    logger.info("DEMO 2: Generación de Imágenes")
    logger.info("=" * 60)

    from app.services.image_service import ImageService
    from config.settings import HUGGINGFACE_API_KEY

    # Verificar que API key esté configurada
    if not HUGGINGFACE_API_KEY:
        logger.warning(
            "⚠️  HUGGINGFACE_API_KEY no configurada. "
            "Define en variables de entorno para probar."
        )
        logger.info("Saltando demo de generación de imágenes")
        return

    try:
        logger.info('Generando imagen para prompt: "Un gato futurista"...')
        image_bytes = ImageService.generate("Un gato futurista")

        if image_bytes:
            saved_path = ImageService.save_image(image_bytes, "./demo_image.png")
            logger.info(f"✓ Imagen generada exitosamente: {saved_path}")
            logger.info(f"  Tamaño: {len(image_bytes)} bytes")
            # Limpiar
            Path(saved_path).unlink()
        else:
            logger.warning("No se generó imagen")

    except RuntimeError as e:
        logger.warning(f"Servicio de generación no disponible: {e}")
    except Exception as e:
        logger.error(f"Error generando imagen: {e}", exc_info=True)


def demo_agents() -> None:
    """Demuestra orquestación con agentes."""
    logger.info("\n" + "=" * 60)
    logger.info("DEMO 3: Pipeline de Agentes")
    logger.info("=" * 60)

    try:
        from app.agents.planner import PlannerAgent
        from app.agents.executor import ExecutorAgent
        from app.agents.analyst import AnalystAgent

        logger.info("Inicializando agentes...")
        planner = PlannerAgent()
        executor = ExecutorAgent()
        analyst = AnalystAgent()

        # Mensaje del usuario
        user_message = "Crea una función en Python que calcule el factorial de un número"
        logger.info(f"Mensaje del usuario: {user_message}\n")

        # 1. Planner - Detectar intención
        logger.info("1️⃣  PLANNER - Detectando intención...")
        plan = planner.run(user_message)
        logger.info(f"   Plan detectado: {plan}")

        # 2. Simular respuesta del LLM
        logger.info("\n2️⃣  LLM - Generando código...")
        response = """
def factorial(n):
    \"\"\"Calcula el factorial de n.\"\"\"
    if n < 0:
        raise ValueError("El número no puede ser negativo")
    if n == 0 or n == 1:
        return 1
    return n * factorial(n - 1)

# Ejemplo de uso
print(factorial(5))  # Output: 120
"""
        logger.info("   Código generado ✓")

        # 3. Executor - Ejecutar código
        logger.info("\n3️⃣  EXECUTOR - Ejecutando código...")
        result = executor.run(plan, response)
        logger.info(f"   Ejecución completada: {result}")

        # 4. Analyst - Analizar resultado
        logger.info("\n4️⃣  ANALYST - Analizando resultado...")
        analysis = analyst.run(result)
        logger.info(f"   Análisis: {analysis}")

        logger.info("\n✓ Pipeline completado exitosamente")

    except ImportError as e:
        logger.error(f"Error importando módulos de agentes: {e}")
    except Exception as e:
        logger.error(f"Error en pipeline de agentes: {e}", exc_info=True)


def demo_client() -> None:
    """Demuestra cliente Python."""
    logger.info("\n" + "=" * 60)
    logger.info("DEMO 4: Cliente Python")
    logger.info("=" * 60)

    try:
        from neuro_ai_client import NeuroAIClient, quick_login

        logger.info("Creando cliente...")
        client = NeuroAIClient("http://localhost:8000")

        logger.info("Verificando salud de API...")
        health = client.health_check()
        logger.info(f"✓ API Status: {health.get('status', 'unknown')}")

        logger.info("\n✓ Cliente inicializado correctamente")

    except Exception as e:
        logger.warning(f"No se puede conectar a API: {e}")
        logger.info("Asegúrate de que la API esté corriendo: python -m uvicorn main_api:app")


def main() -> None:
    """Ejecuta todas las demostraciones."""
    logger.info("\n🤖 NEURO AI 2.0 - Demostración de Características\n")

    try:
        demo_file_service()
        demo_image_generation()
        demo_agents()
        demo_client()

        logger.info("\n" + "=" * 60)
        logger.info("✅ Demostración completada")
        logger.info("=" * 60)

    except KeyboardInterrupt:
        logger.info("\n⏸️  Demostración interrumpida por usuario")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Error inesperado: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
