"""
Configuración de distribución de paquete Neuro AI.

Permite instalación editable:
    pip install -e .

Instalación con dependencies de desarrollo:
    pip install -e ".[dev]"
"""

import logging
from pathlib import Path
from typing import List

from setuptools import setup, find_packages

logger = logging.getLogger(__name__)

# Obtener ruta base del proyecto
BASE_DIR = Path(__file__).parent.resolve()


def read_file(filepath: Path) -> str:
    """
    Lee el contenido de un archivo de texto.

    Args:
        filepath (Path): Ruta al archivo.

    Returns:
        str: Contenido del archivo, vacío si no existe.
    """
    if not filepath.exists():
        logger.warning(f"Archivo no encontrado: {filepath}")
        return ""
    return filepath.read_text(encoding="utf-8")


def read_requirements(filepath: Path) -> List[str]:
    """
    Lee y parsea archivo de requisitos.

    Args:
        filepath (Path): Ruta al archivo requirements.txt.

    Returns:
        List[str]: Lista de paquetes (sin comentarios ni líneas vacías).
    """
    content = read_file(filepath)
    requirements: List[str] = []

    for line in content.split("\n"):
        line = line.strip()
        # Ignorar comentarios y líneas vacías
        if line and not line.startswith("#"):
            requirements.append(line)

    logger.info(f"Requisitos cargados de {filepath.name}: {len(requirements)} paquetes")
    return requirements


# Leer archivos de configuración
README_FILE = BASE_DIR / "README.md"
REQUIREMENTS_FILE = BASE_DIR / "requirements.txt"
DEV_REQUIREMENTS_FILE = BASE_DIR / "requirements-dev.txt"

long_description = read_file(README_FILE)
install_requires = read_requirements(REQUIREMENTS_FILE)
dev_requires = read_requirements(DEV_REQUIREMENTS_FILE)

setup(
    name="neuro-ai",
    version="2.0.0",
    author="IA Development Team",
    author_email="support@neuro-ai.local",
    description="Advanced AI assistant with code generation, file operations, and image creation",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/neuro-ai",
    project_urls={
        "Bug Tracker": "https://github.com/yourusername/neuro-ai/issues",
        "Documentation": "https://github.com/yourusername/neuro-ai#readme",
        "Source Code": "https://github.com/yourusername/neuro-ai",
    },
    packages=find_packages(
        exclude=["tests", "tests.*", "mobile", "*.tests.*", "__pycache__", "*.pyc"]
    ),
    python_requires=">=3.11",
    install_requires=install_requires,
    extras_require={
        "dev": dev_requires,
        "all": install_requires + dev_requires,
    },
    entry_points={
        "console_scripts": [
            "neuro-ai-cli=neuro_ai_cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Internet :: WWW/HTTP",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Operating System :: OS Independent",
    ],
    keywords=[
        "ai",
        "assistant",
        "chatbot",
        "code-generation",
        "llm",
        "image-generation",
        "nlp",
    ],
    zip_safe=False,
    include_package_data=True,
)
