"""
Configuration management by environment
Supports: development, testing, production
"""

import os
from typing import Literal

# Detect environment
ENV = os.getenv("ENV", "development").lower()

# Base Configuration
class Config:
    """Base configuration"""
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./neuro_ai.db")
    
    # LLM Configuration
    MODEL_NAME: str = os.getenv("MODEL_NAME", "mistral")
    OLLAMA_HOST: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    LLM_TIMEOUT: int = int(os.getenv("LLM_TIMEOUT", "120"))
    LLM_RETRY_COUNT: int = int(os.getenv("LLM_RETRY_COUNT", "3"))
    LLM_RETRY_DELAY: float = float(os.getenv("LLM_RETRY_DELAY", "1.5"))
    
    # Image Generation
    HUGGINGFACE_API_KEY: str = os.getenv("HUGGINGFACE_API_KEY", "")
    IMAGE_GENERATION_MODEL: str = os.getenv(
        "IMAGE_GENERATION_MODEL", 
        "stabilityai/stable-diffusion-2-1"
    )
    IMAGE_TIMEOUT: int = int(os.getenv("IMAGE_TIMEOUT", "60"))
    
    # File Management
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", "50000000"))  # 50MB
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")
    ALLOWED_EXTENSIONS: list = ["pdf", "docx", "txt", "md", "py", "json", "log"]
    
    # API Configuration
    API_WORKERS: int = int(os.getenv("API_WORKERS", "4"))
    API_TIMEOUT: int = int(os.getenv("API_TIMEOUT", "120"))
    
    # JWT
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))
    
    # CORS
    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://localhost:8100",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
    ]
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Feature Flags
    ENABLE_CACHE: bool = False
    CACHE_TTL: int = 300
    ENABLE_MONITORING: bool = False
    
    @classmethod
    def validate(cls) -> bool:
        """Validate critical configuration"""
        if not cls.SECRET_KEY or cls.SECRET_KEY == "dev-secret-key-change-in-production":
            return False
        return True


class DevelopmentConfig(Config):
    """Development environment configuration"""
    DEBUG = True
    TESTING = False
    LOG_LEVEL = "DEBUG"
    DATABASE_URL = "sqlite:///./neuro_ai_dev.db"
    CORS_ORIGINS = ["*"]  # Allow all origins in development
    LLM_TIMEOUT = 30
    JWT_EXPIRE_MINUTES = 1440  # 24 hours


class TestingConfig(Config):
    """Testing environment configuration"""
    DEBUG = True
    TESTING = True
    LOG_LEVEL = "WARNING"
    DATABASE_URL = "sqlite:///:memory:"  # In-memory database
    CORS_ORIGINS = ["*"]
    LLM_TIMEOUT = 5
    JWT_EXPIRE_MINUTES = 60


class ProductionConfig(Config):
    """Production environment configuration"""
    DEBUG = False
    TESTING = False
    LOG_LEVEL = "WARNING"
    
    # Strict CORS in production
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "https://yourdomain.com").split(",")
    
    # Security
    API_WORKERS = 8
    ENABLE_CACHE = True
    ENABLE_MONITORING = True
    
    @classmethod
    def validate(cls) -> bool:
        """Strict validation for production"""
        # Check critical secrets
        if not cls.SECRET_KEY or cls.SECRET_KEY == "dev-secret-key-change-in-production":
            raise ValueError("Fatal: SECRET_KEY not configured for production")
        
        if not cls.HUGGINGFACE_API_KEY:
            print("Warning: HUGGINGFACE_API_KEY not configured - image generation disabled")
        
        # Ensure PostgreSQL in production (not SQLite)
        if "sqlite" in cls.DATABASE_URL:
            print("Warning: Using SQLite in production. Recommend PostgreSQL for scaling.")
        
        return True


# Load environment-specific config
config_by_env = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}

# Get active config
ACTIVE_CONFIG = config_by_env.get(ENV, DevelopmentConfig)

# Validate on import
try:
    ACTIVE_CONFIG.validate()
except ValueError as e:
    print(f"Configuration error: {e}")

# Create uploads directory if it doesn't exist
os.makedirs(ACTIVE_CONFIG.UPLOAD_DIR, exist_ok=True)

# Export settings
if __name__ == "__main__":
    print(f"Active Environment: {ENV}")
    print(f"Config Class: {ACTIVE_CONFIG.__name__}")
    print(f"Database: {ACTIVE_CONFIG.DATABASE_URL}")
    print(f"Model: {ACTIVE_CONFIG.MODEL_NAME}")
    print(f"Workers: {ACTIVE_CONFIG.API_WORKERS}")
    print(f"Debug: {ACTIVE_CONFIG.DEBUG}")
