import logging
from typing import Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.core.llm import LLM
from app.agents.planner import PlannerAgent
from app.agents.executor import ExecutorAgent
from app.agents.analyst import AnalystAgent
from app.services.memory_service import MemoryService

logger = logging.getLogger(__name__)

# Inicializar agentes (singleton)
llm = LLM()
planner = PlannerAgent()
executor = ExecutorAgent()
analyst = AnalystAgent()

# Configuración del sistema
SYSTEM_PROMPT = (
    "Eres una IA asistente profesional. "
    "Responde siempre en el mismo idioma que el usuario. "
    "Sé conciso, preciso y útil."
)
CONTEXT_WINDOW = 10  # Últimos N mensajes para contexto


def run(user_id: int, message: str, db: Session) -> Dict[str, Any]:
    """Pipeline principal de procesamiento de solicitudes.
    
    1. Valida entrada (user_id, message)
    2. Planifica intenciones
    3. Recupera contexto histórico
    4. Genera respuesta con LLM
    5. Ejecuta acciones según plan
    6. Analiza resultados
    7. Persiste el intercambio
    
    Args:
        user_id: ID del usuario
        message: Mensaje del usuario
        db: Sesión de base de datos
        
    Returns:
        Dict con respuesta, plan, ejecución y análisis
        
    Raises:
        HTTPException: Para errores de validación o LLM
    """
    # Validar entrada
    if not user_id or user_id <= 0:
        logger.error(f"user_id inválido: {user_id}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="user_id debe ser un número positivo"
        )

    if not message or not message.strip():
        logger.warning(f"Mensaje vacío para user_id={user_id}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El mensaje no puede estar vacío"
        )

    logger.info(f"Procesando solicitud: user_id={user_id}, msg_len={len(message)}")
    memory = MemoryService(db)

    try:
        # 1. Detectar intenciones
        plan = planner.run(message)
        logger.debug(f"Plan: {plan}")

        # 2. Recuperar contexto histórico
        history = memory.get_context(user_id, limit=CONTEXT_WINDOW)
        logger.debug(f"Contexto: {len(history)} mensajes previos")

        # 3. Generar respuesta con LLM
        response = llm.generate(SYSTEM_PROMPT, history, message)
        logger.info(f"Respuesta generada: {len(response)} caracteres")

    except RuntimeError as e:
        # Error del LLM - No exponer detalle técnico al cliente
        logger.error(f"LLM error para user_id={user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="El servicio de IA no está disponible. Intente más tarde."
        )
    except ValueError as e:
        logger.warning(f"Validación error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    try:
        # 4. Ejecutar acciones
        exec_result = executor.run(plan, response)
        logger.debug(f"Ejecución: {exec_result['action']}")

        # 5. Analizar resultado
        analysis = analyst.run(exec_result)
        logger.debug(f"Análisis: {analysis['status']}")

        # 6. Persistir en BD
        memory.add(user_id, "user", message)
        memory.add(user_id, "assistant", response)
        logger.debug(f"Intercambio persistido para user_id={user_id}")

        return {
            "response": response,
            "plan": plan,
            "execution": exec_result,
            "analysis": analysis,
        }

    except Exception as e:
        logger.exception(f"Pipeline error para user_id={user_id}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno al procesar la solicitud. Por favor intente de nuevo."
        )
