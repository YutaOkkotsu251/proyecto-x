import re
import logging
from typing import List, Dict, Optional, Set

logger = logging.getLogger(__name__)

INTENT_PATTERNS: Dict[str, List[str]] = {
    "analizar": [
        r"\banaliz[a-z]*\b",
        r"\bexamin[a-z]*\b",
        r"\brevisar?\b",
        r"\bevalú[a-z]*\b",
        r"\binspecciona[a-z]*\b",
    ],
    "generar": [
        r"\bcrea[a-z]*\b",
        r"\bgenera[a-z]*\b",
        r"\bescribe[a-z]*\b",
        r"\bprograma[a-z]*\b",
        r"\bcodi[a-z]*\b",
        r"\bhaz\b",
        r"\bbuilda[a-z]*\b",
        r"\bescrib[a-z]*\b",
    ],
    "buscar": [
        r"\bbusca[a-z]*\b",
        r"\bencu[a-z]*entra[a-z]*\b",
        r"\bdime\b",
        r"\bqué\b",
        r"\bcuál[a-z]*\b",
    ],
    "resumir": [
        r"\bresum[a-z]*\b",
        r"\bsintetiz[a-z]*\b",
        r"\bcondensa[a-z]*\b",
    ],
    "leer": [
        r"\blee[a-z]*\b",
        r"\bmuéstram[a-z]*\b",
        r"\babre\b",
        r"\bconten[a-z]*\b",
    ],
    "imagen": [
        r"\bimagen[a-z]*\b",
        r"\bdibujo[a-z]*\b",
        r"\bpintur[a-z]*\b",
        r"\bgenera[a-z]*\s+imag",
        r"\bdibuja[a-z]*\b",
        r"\bcrea[a-z]*\s+vis",
    ],
}



class PlannerAgent:
    """Agente para detectar intenciones en mensajes de usuario usando NLP + Regex."""

    def __init__(self) -> None:
        """Inicializa el agente. Intenta cargar modelo spaCy, cae back a regex."""
        self.nlp: Optional[object] = None
        self._load_spacy_model()
        logger.info("PlannerAgent inicializado. spaCy: %s", "disponible" if self.nlp else "no disponible")

    def _load_spacy_model(self) -> None:
        """Intenta cargar modelo spaCy. Si falla, se usa regex."""
        try:
            import spacy
            self.nlp = spacy.load("es_core_news_sm")
            logger.info("Modelo spaCy 'es_core_news_sm' cargado exitosamente")
        except Exception as e:
            logger.warning(f"No se pudo cargar spaCy: {e}. Usando regex como fallback.")
            self.nlp = None

    def run(self, text: str) -> List[str]:
        """Detecta intenciones en un mensaje.
        
        Args:
            text: Mensaje del usuario
            
        Returns:
            Lista de intenciones detectadas (siempre incluye 'responder')
        """
        if not text or not text.strip():
            logger.warning("Texto vacío recibido")
            return ["responder"]

        intents = self._detect_intents(text)

        # Garantizar que 'responder' siempre está presente
        if not intents:
            intents = ["responder"]
        elif "responder" not in intents:
            intents.append("responder")

        logger.debug(f"Intenciones detectadas: {intents}")
        return intents

    def _detect_intents(self, text: str) -> List[str]:
        """Delegate a spaCy o regex según disponibilidad."""
        if self.nlp:
            return self._detect_intents_spacy(text)
        return self._detect_intents_regex(text)

    def _detect_intents_regex(self, text: str) -> List[str]:
        """Detecta intenciones usando expresiones regulares.
        
        Args:
            text: Texto a analizar
            
        Returns:
            Lista de intenciones detectadas
        """
        normalized = text.lower()
        intents: List[str] = []

        for intent, patterns in INTENT_PATTERNS.items():
            if any(re.search(p, normalized) for p in patterns):
                intents.append(intent)

        logger.debug(f"Regex detectó: {intents}")
        return intents

    def _detect_intents_spacy(self, text: str) -> List[str]:
        """Detecta intenciones usando spaCy NLP.
        
        Args:
            text: Texto a analizar
            
        Returns:
            Lista de intenciones detectadas
        """
        if not self.nlp:
            return self._detect_intents_regex(text)

        try:
            doc = self.nlp(text)
            lemmas: Set[str] = {token.lemma_.lower() for token in doc if not token.is_stop and not token.is_punct}

            intent_map: Dict[str, Set[str]] = {
                "analizar": {"analizar", "revisar", "evaluar", "inspeccionar", "examinar"},
                "generar": {"crear", "generar", "escribir", "programar", "codificar", "hacer"},
                "buscar": {"buscar", "encontrar", "consultar", "dime", "qué", "cuál"},
                "resumir": {"resumir", "sintetizar", "condensar"},
            }

            intents: List[str] = []
            for intent, keywords in intent_map.items():
                if lemmas & keywords:
                    intents.append(intent)

            logger.debug(f"spaCy detectó: {intents}")
            return intents
        except Exception as e:
            logger.error(f"Error en spaCy, fallback a regex: {e}")
            return self._detect_intents_regex(text)

