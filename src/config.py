"""
Configuration module for the Fixed Income Risk System.

Loads configuration from environment variables and YAML files.
"""

from pathlib import Path
from typing import Optional, Dict, Any
import logging

from pydantic import Field
from pydantic_settings import BaseSettings
import yaml

logger = logging.getLogger(__name__)


class AzureOpenAISettings(BaseSettings):
    """Azure OpenAI configuration."""
    
    api_key: str = Field(default="", alias="AZURE_OPENAI_API_KEY")
    endpoint: str = Field(default="", alias="AZURE_OPENAI_ENDPOINT")
    deployment_name: str = Field(default="gpt-4", alias="AZURE_OPENAI_DEPLOYMENT_NAME")
    api_version: str = Field(default="2024-02-15-preview", alias="AZURE_OPENAI_API_VERSION")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


class LocalLLMSettings(BaseSettings):
    """Local LLM configuration."""
    
    endpoint: str = Field(default="http://localhost:8000", alias="LOCAL_LLM_ENDPOINT")
    embedding_endpoint: str = Field(
        default="http://localhost:8001", alias="LOCAL_EMBEDDING_ENDPOINT"
    )
    
    class Config:
        env_file = ".env"
        case_sensitive = False


class EmbeddingSettings(BaseSettings):
    """Embedding model configuration."""
    
    model: str = Field(default="text-embedding-ada-002", alias="EMBEDDING_MODEL")
    deployment_name: Optional[str] = Field(
        default=None, alias="EMBEDDING_DEPLOYMENT_NAME"
    )
    
    class Config:
        env_file = ".env"
        case_sensitive = False


class VectorStoreSettings(BaseSettings):
    """Vector store configuration."""
    
    type: str = Field(default="chromadb", alias="VECTOR_STORE_TYPE")
    path: str = Field(default="./data/vectorstore", alias="VECTOR_STORE_PATH")
    
    # Pinecone
    pinecone_api_key: Optional[str] = Field(default=None, alias="PINECONE_API_KEY")
    pinecone_environment: Optional[str] = Field(
        default="gcp-starter", alias="PINECONE_ENVIRONMENT"
    )
    pinecone_index_name: Optional[str] = Field(
        default="fixed-income-rag", alias="PINECONE_INDEX_NAME"
    )
    
    class Config:
        env_file = ".env"
        case_sensitive = False


class MicrosoftSettings(BaseSettings):
    """Microsoft Azure AD and Graph API configuration."""
    
    tenant_id: str = Field(default="", alias="AZURE_TENANT_ID")
    client_id: str = Field(default="", alias="AZURE_CLIENT_ID")
    client_secret: str = Field(default="", alias="AZURE_CLIENT_SECRET")
    redirect_uri: str = Field(default="http://localhost:8501", alias="AZURE_REDIRECT_URI")
    
    graph_api_version: str = Field(default="v1.0", alias="MS_GRAPH_API_VERSION")
    sharepoint_site_id: Optional[str] = Field(
        default=None, alias="MS_SHAREPOINT_SITE_ID"
    )
    onedrive_folder_id: Optional[str] = Field(
        default=None, alias="MS_ONEDRIVE_FOLDER_ID"
    )
    
    class Config:
        env_file = ".env"
        case_sensitive = False


class RAGSettings(BaseSettings):
    """RAG pipeline configuration."""
    
    chunk_size: int = Field(default=1000, alias="RAG_CHUNK_SIZE")
    chunk_overlap: int = Field(default=200, alias="RAG_CHUNK_OVERLAP")
    k_retrieved_documents: int = Field(default=5, alias="RAG_K_RETRIEVED_DOCUMENTS")
    similarity_threshold: float = Field(default=0.5, alias="RAG_SIMILARITY_THRESHOLD")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


class AppSettings(BaseSettings):
    """Main application configuration."""
    
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    debug: bool = Field(default=False, alias="DEBUG")
    llm_backend: str = Field(default="azure", alias="LLM_BACKEND")  # 'azure' or 'local'
    
    # Paths
    curve_config_path: str = Field(
        default="./config/curves.yaml", alias="CURVE_CONFIG_PATH"
    )
    shock_config_path: str = Field(
        default="./config/shocks.yaml", alias="SHOCK_CONFIG_PATH"
    )
    rating_buckets_path: str = Field(
        default="./config/rating_buckets.yaml", alias="RATING_BUCKETS_PATH"
    )
    
    class Config:
        env_file = ".env"
        case_sensitive = False


class Settings(BaseSettings):
    """Root settings that combines all configuration sections."""
    
    app: AppSettings = Field(default_factory=AppSettings)
    azure_openai: AzureOpenAISettings = Field(default_factory=AzureOpenAISettings)
    local_llm: LocalLLMSettings = Field(default_factory=LocalLLMSettings)
    embedding: EmbeddingSettings = Field(default_factory=EmbeddingSettings)
    vector_store: VectorStoreSettings = Field(default_factory=VectorStoreSettings)
    microsoft: MicrosoftSettings = Field(default_factory=MicrosoftSettings)
    rag: RAGSettings = Field(default_factory=RAGSettings)
    
    @classmethod
    def from_env(cls) -> "Settings":
        """Load settings from environment variables and .env file."""
        return cls()


def load_yaml_config(path: str) -> Dict[str, Any]:
    """Load YAML configuration file."""
    config_path = Path(path)
    if not config_path.exists():
        logger.warning(f"Configuration file not found: {path}")
        return {}
    
    with open(config_path, "r") as f:
        return yaml.safe_load(f) or {}


# Global settings instance
settings = Settings.from_env()
