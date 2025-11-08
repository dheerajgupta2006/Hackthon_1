"""
Configuration Management for Invoice-PO Reconciliation System
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    # API Keys
    GOOGLE_API_KEY: str = ""
    
    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: Optional[str] = None
    
    # Blockchain
    WEB3_PROVIDER_URI: str = "http://127.0.0.1:7545"
    BLOCKCHAIN_ACCOUNT: Optional[str] = None
    
    # Paths
    BASE_DIR: Path = Path(__file__).parent
    DATA_DIR: Path = BASE_DIR / "data"
    TEMP_UPLOAD_DIR: Path = DATA_DIR / "temp"
    PO_REPOSITORY_DIR: Path = DATA_DIR / "po_repository"
    INVOICES_DIR: Path = DATA_DIR / "invoices"
    INVOICE_DIR: Path = DATA_DIR / "invoices"  # Alias for compatibility
    VECTOR_STORE_PATH: Path = DATA_DIR / "vector_store"
    CHROMA_PERSIST_DIR: Path = DATA_DIR / "chroma_db"
    SQLITE_DB_PATH: Path = DATA_DIR / "invoice_po.db"
    
    # Models
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    OCR_LANGUAGE: str = "eng"
    
    # Gamification
    POINTS_ZERO_MISMATCH: int = 100
    POINTS_WITH_MISMATCH: int = 30
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    STREAMLIT_PORT: int = 8501
    
    # Required columns for validation
    REQUIRED_COLUMNS: list = [
        'Invoice_Number', 'PO_Number', 'Product_ID',
        'Quantity_Inv', 'Quantity_PO',
        'Price_Inv', 'Price_PO',
        'Line_Total_Inv', 'Line_Total_PO'
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = True
    
    def create_directories(self):
        """Create necessary directories if they don't exist"""
        directories = [
            self.DATA_DIR,
            self.TEMP_UPLOAD_DIR,
            self.PO_REPOSITORY_DIR,
            self.INVOICES_DIR,
            self.VECTOR_STORE_PATH,
            self.CHROMA_PERSIST_DIR,
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
settings.create_directories()
