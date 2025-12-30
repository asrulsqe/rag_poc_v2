"""
Configuration settings for the RAG system.
Uses pydantic-settings for environment variable management.
"""

from enum import Enum
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class LLMProvider(str, Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    CLAUDE = "claude"
    BEDROCK = "bedrock"
    OLLAMA = "ollama"
    GEMINI = "gemini"


class EmbeddingProvider(str, Enum):
    """Supported embedding providers."""
    OPENAI = "openai"
    BEDROCK = "bedrock"
    OLLAMA = "ollama"


class VectorDBProvider(str, Enum):
    """Supported vector database providers."""
    MILVUS = "milvus"
    QDRANT = "qdrant"
    PGVECTOR = "pgvector"


class LoggerType(str, Enum):
    """Supported logger types."""
    LOGURU = "loguru"
    FILE = "file"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application settings
    app_name: str = Field(default="RAG System", description="Application name")
    app_version: str = Field(default="1.0.0", description="Application version")
    debug: bool = Field(default=False, description="Debug mode")
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")
    
    # LLM settings
    llm_provider: LLMProvider = Field(default=LLMProvider.OPENAI, description="LLM provider")
    llm_model: str = Field(default="gpt-4o", description="LLM model name")
    llm_temperature: float = Field(default=0.7, description="LLM temperature")
    llm_max_tokens: int = Field(default=4096, description="Max tokens for LLM response")
    
    # Vision model settings
    vision_model: str = Field(default="gpt-4o", description="Vision model name")
    
    # OpenAI settings
    openai_api_key: Optional[str] = Field(default=None, description="OpenAI API key")
    openai_base_url: Optional[str] = Field(default=None, description="OpenAI base URL")
    
    # Anthropic/Claude settings
    anthropic_api_key: Optional[str] = Field(default=None, description="Anthropic API key")
    
    # AWS Bedrock settings
    aws_access_key_id: Optional[str] = Field(default=None, description="AWS access key ID")
    aws_secret_access_key: Optional[str] = Field(default=None, description="AWS secret access key")
    aws_region: str = Field(default="us-east-1", description="AWS region")
    bedrock_model_id: str = Field(
        default="anthropic.claude-3-sonnet-20240229-v1:0",
        description="Bedrock model ID"
    )
    
    # Ollama settings
    ollama_base_url: str = Field(default="http://localhost:11434", description="Ollama base URL")
    ollama_model: str = Field(default="llama3.2", description="Ollama model name")
    
    # Google Gemini settings
    google_api_key: Optional[str] = Field(default=None, description="Google API key for Gemini")
    gemini_model: str = Field(default="gemini-1.5-pro", description="Gemini model name")
    
    # Embedding settings
    embedding_provider: EmbeddingProvider = Field(
        default=EmbeddingProvider.OPENAI,
        description="Embedding provider"
    )
    embedding_model: str = Field(default="text-embedding-3-small", description="Embedding model name")
    embedding_dimension: int = Field(default=1536, description="Embedding dimension")
    
    # Vector DB settings
    vector_db_provider: VectorDBProvider = Field(
        default=VectorDBProvider.QDRANT,
        description="Vector DB provider"
    )
    vector_db_collection: str = Field(default="rag_documents", description="Vector DB collection name")
    
    # Milvus settings
    milvus_host: str = Field(default="localhost", description="Milvus host")
    milvus_port: int = Field(default=19530, description="Milvus port")
    milvus_user: Optional[str] = Field(default=None, description="Milvus user")
    milvus_password: Optional[str] = Field(default=None, description="Milvus password")
    
    # Qdrant settings
    qdrant_host: str = Field(default="localhost", description="Qdrant host")
    qdrant_port: int = Field(default=6333, description="Qdrant port")
    qdrant_api_key: Optional[str] = Field(default=None, description="Qdrant API key")
    qdrant_grpc_port: int = Field(default=6334, description="Qdrant gRPC port")
    
    # PgVector settings
    postgres_host: str = Field(default="localhost", description="PostgreSQL host")
    postgres_port: int = Field(default=5432, description="PostgreSQL port")
    postgres_user: str = Field(default="postgres", description="PostgreSQL user")
    postgres_password: str = Field(default="postgres", description="PostgreSQL password")
    postgres_db: str = Field(default="rag_db", description="PostgreSQL database name")
    
    # Logging settings
    logger_type: LoggerType = Field(default=LoggerType.LOGURU, description="Logger type")
    log_level: str = Field(default="INFO", description="Log level")
    log_file_path: str = Field(default="logs/app.log", description="Log file path")
    log_rotation: str = Field(default="10 MB", description="Log rotation size")
    log_retention: str = Field(default="7 days", description="Log retention period")
    
    # RAG settings
    rag_top_k: int = Field(default=5, description="Number of documents to retrieve")
    rag_score_threshold: float = Field(default=0.7, description="Minimum similarity score")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()
