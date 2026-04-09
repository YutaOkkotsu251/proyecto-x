import os
import logging
from typing import Optional

try:
    import pypdf
except ImportError:
    pypdf = None

try:
    import docx
except ImportError:
    docx = None

logger = logging.getLogger(__name__)

try:
    import magic
except ImportError:
    magic = None

ALLOWED_MIME_TYPES = {
    "text/plain",
    "application/json",
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


class FileService:
    """Servicio para lectura de múltiples formatos de archivo."""
    @staticmethod
    def _read_txt(path: str) -> str:
        """Lee archivos de texto."""
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error leyendo archivo TXT {path}: {e}")
            raise

    @staticmethod
    def _read_pdf(path: str) -> str:
        """Lee archivos PDF con extracción de texto."""
        if not pypdf:
            logger.error("pypdf no está instalado")
            raise RuntimeError("pypdf no está instalado")

        try:
            text = []
            reader = pypdf.PdfReader(path)
            for page in reader.pages:
                extracted = page.extract_text() or ""
                text.append(extracted)
            result = "\n".join(text)
            logger.info(f"PDF leído exitosamente: {path} ({len(result)} caracteres)")
            return result
        except Exception as e:
            logger.error(f"Error leyendo PDF {path}: {e}")
            raise

    @staticmethod
    def _read_docx(path: str) -> str:
        """Lee archivos Word DOCX."""
        if not docx:
            logger.error("python-docx no está instalado")
            raise RuntimeError("python-docx no está instalado")

        try:
            document = docx.Document(path)
            paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
            result = "\n".join(paragraphs)
            logger.info(f"DOCX leído exitosamente: {path} ({len(result)} caracteres)")
            return result
        except Exception as e:
            logger.error(f"Error leyendo DOCX {path}: {e}")
            raise

    @classmethod
    def read_file(cls, path: str, max_size_mb: int = 50) -> str:
        """Lee contenido de un archivo con validaciones.
        
        Args:
            path: Ruta del archivo
            max_size_mb: Tamaño máximo permitido en MB
            
        Returns:
            Contenido del archivo
            
        Raises:
            FileNotFoundError: Si el archivo no existe
            ValueError: Si la extensión no es soportada o archivo demasiado grande
        """
        if not os.path.exists(path):
            logger.warning(f"Archivo no encontrado: {path}")
            raise FileNotFoundError(f"Archivo no encontrado: {path}")

        # Validar tamaño
        file_size_mb = os.path.getsize(path) / (1024 * 1024)
        if file_size_mb > max_size_mb:
            logger.error(f"Archivo demasiado grande: {file_size_mb}MB > {max_size_mb}MB")
            raise ValueError(f"Archivo demasiado grande: {file_size_mb:.1f}MB")

        # Validar tipo MIME (si está disponible python-magic)
        if magic:
            mime_type = magic.from_file(path, mime=True)
            if mime_type not in ALLOWED_MIME_TYPES:
                logger.error(f"MIME no permitido: {mime_type}")
                raise ValueError(f"MIME no permitido: {mime_type}")
            logger.debug(f"MIME validado: {mime_type}")
        else:
            logger.warning("python-magic no disponible: se omite validación MIME")

        ext = os.path.splitext(path)[1].lower()
        
        if ext in [".txt", ".md", ".py", ".json", ".log"]:
            return cls._read_txt(path)
        elif ext == ".pdf":
            return cls._read_pdf(path)
        elif ext == ".docx":
            return cls._read_docx(path)
        else:
            logger.error(f"Extensión no soportada: {ext}")
            raise ValueError(f"Extensión de archivo no soportada: {ext}")
