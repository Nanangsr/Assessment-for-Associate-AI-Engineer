import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    Centralized Configuration using Pydantic.
    """
    # App Config
    APP_TITLE: str = "Learning RAG Demo (Refactored)"
    
    # Vector Configuration
    VECTOR_SIZE: int = 128
    
    # Storage Configuration
    USE_QDRANT: bool = False 
    
    # Qdrant Config
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_COLLECTION: str = "demo_collection"

    # Konfigurasi Pydantic V2
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

# Instansiasi settings sekali saja
settings = Settings()