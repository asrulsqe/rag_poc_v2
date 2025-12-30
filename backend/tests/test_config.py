"""
Tests for configuration module.
"""

import pytest
from app.config import (
    Settings,
    LLMProvider,
    EmbeddingProvider,
    VectorDBProvider,
    LoggerType,
)


class TestSettings:
    """Tests for Settings class."""
    
    def test_default_settings(self):
        """Test default settings values."""
        settings = Settings()
        
        assert settings.app_name == "RAG System"
        assert settings.app_version == "1.0.0"
        assert settings.debug is False
        assert settings.host == "0.0.0.0"
        assert settings.port == 8000
    
    def test_llm_settings(self):
        """Test LLM settings."""
        settings = Settings(
            llm_provider=LLMProvider.CLAUDE,
            llm_model="claude-3-5-sonnet",
            llm_temperature=0.5,
        )
        
        assert settings.llm_provider == LLMProvider.CLAUDE
        assert settings.llm_model == "claude-3-5-sonnet"
        assert settings.llm_temperature == 0.5
    
    def test_embedding_settings(self):
        """Test embedding settings."""
        settings = Settings(
            embedding_provider=EmbeddingProvider.OLLAMA,
            embedding_model="nomic-embed-text",
            embedding_dimension=768,
        )
        
        assert settings.embedding_provider == EmbeddingProvider.OLLAMA
        assert settings.embedding_model == "nomic-embed-text"
        assert settings.embedding_dimension == 768
    
    def test_vector_db_settings(self):
        """Test vector database settings."""
        settings = Settings(
            vector_db_provider=VectorDBProvider.PGVECTOR,
            vector_db_collection="my_collection",
        )
        
        assert settings.vector_db_provider == VectorDBProvider.PGVECTOR
        assert settings.vector_db_collection == "my_collection"
    
    def test_logger_settings(self):
        """Test logger settings."""
        settings = Settings(
            logger_type=LoggerType.FILE,
            log_level="DEBUG",
            log_file_path="logs/test.log",
        )
        
        assert settings.logger_type == LoggerType.FILE
        assert settings.log_level == "DEBUG"
        assert settings.log_file_path == "logs/test.log"


class TestEnums:
    """Tests for configuration enums."""
    
    def test_llm_provider_values(self):
        """Test LLM provider enum values."""
        assert LLMProvider.OPENAI.value == "openai"
        assert LLMProvider.CLAUDE.value == "claude"
        assert LLMProvider.BEDROCK.value == "bedrock"
        assert LLMProvider.OLLAMA.value == "ollama"
    
    def test_embedding_provider_values(self):
        """Test embedding provider enum values."""
        assert EmbeddingProvider.OPENAI.value == "openai"
        assert EmbeddingProvider.BEDROCK.value == "bedrock"
        assert EmbeddingProvider.OLLAMA.value == "ollama"
    
    def test_vector_db_provider_values(self):
        """Test vector DB provider enum values."""
        assert VectorDBProvider.MILVUS.value == "milvus"
        assert VectorDBProvider.QDRANT.value == "qdrant"
        assert VectorDBProvider.PGVECTOR.value == "pgvector"
    
    def test_logger_type_values(self):
        """Test logger type enum values."""
        assert LoggerType.LOGURU.value == "loguru"
        assert LoggerType.FILE.value == "file"
