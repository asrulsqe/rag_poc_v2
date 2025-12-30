"""
Tests for embedding providers.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock

from app.core.embeddings.base import BaseEmbedding
from app.core.embeddings.openai_embeddings import OpenAIEmbedding
from app.core.embeddings.bedrock_embeddings import BedrockEmbedding
from app.core.embeddings.ollama_embeddings import OllamaEmbedding
from app.core.embeddings.factory import EmbeddingFactory
from app.config import Settings, EmbeddingProvider


class TestBaseEmbedding:
    """Tests for BaseEmbedding abstract class."""
    
    def test_base_embedding_cannot_instantiate(self):
        """Test that BaseEmbedding cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BaseEmbedding(model="test-model")


class TestOpenAIEmbedding:
    """Tests for OpenAI embedding provider."""
    
    def test_initialization(self):
        """Test OpenAI embedding initialization."""
        embedding = OpenAIEmbedding(
            model="text-embedding-3-small",
            dimension=1536,
            api_key="test-key",
        )
        
        assert embedding.model == "text-embedding-3-small"
        assert embedding.dimension == 1536
        assert embedding.api_key == "test-key"
    
    @pytest.mark.asyncio
    async def test_embed_text(self):
        """Test embed_text method."""
        embedding = OpenAIEmbedding(
            model="text-embedding-3-small",
            api_key="test-key",
        )
        
        # Mock the client
        mock_embeddings = [[0.1] * 1536]
        embedding._client = MagicMock()
        embedding._client.aembed_documents = AsyncMock(return_value=mock_embeddings)
        
        result = await embedding.embed_text("Hello world")
        
        assert len(result) == 1536
        assert result == [0.1] * 1536
    
    @pytest.mark.asyncio
    async def test_embed_texts(self):
        """Test embed_texts method."""
        embedding = OpenAIEmbedding(
            model="text-embedding-3-small",
            api_key="test-key",
        )
        
        mock_embeddings = [[0.1] * 1536, [0.2] * 1536]
        embedding._client = MagicMock()
        embedding._client.aembed_documents = AsyncMock(return_value=mock_embeddings)
        
        result = await embedding.embed_texts(["Hello", "World"])
        
        assert len(result) == 2
        assert len(result[0]) == 1536
    
    @pytest.mark.asyncio
    async def test_embed_query(self):
        """Test embed_query method."""
        embedding = OpenAIEmbedding(
            model="text-embedding-3-small",
            api_key="test-key",
        )
        
        mock_embedding = [0.1] * 1536
        embedding._client = MagicMock()
        embedding._client.aembed_query = AsyncMock(return_value=mock_embedding)
        
        result = await embedding.embed_query("What is ML?")
        
        assert len(result) == 1536


class TestBedrockEmbedding:
    """Tests for Bedrock embedding provider."""
    
    def test_initialization(self):
        """Test Bedrock embedding initialization."""
        embedding = BedrockEmbedding(
            model="amazon.titan-embed-text-v1",
            region_name="us-east-1",
        )
        
        assert embedding.model == "amazon.titan-embed-text-v1"
        assert embedding.region_name == "us-east-1"


class TestOllamaEmbedding:
    """Tests for Ollama embedding provider."""
    
    def test_initialization(self):
        """Test Ollama embedding initialization."""
        embedding = OllamaEmbedding(
            model="nomic-embed-text",
            dimension=768,
            base_url="http://localhost:11434",
        )
        
        assert embedding.model == "nomic-embed-text"
        assert embedding.dimension == 768
        assert embedding.base_url == "http://localhost:11434"


class TestEmbeddingFactory:
    """Tests for embedding factory."""
    
    def test_create_openai_embedding(self, test_settings):
        """Test creating OpenAI embedding."""
        test_settings.embedding_provider = EmbeddingProvider.OPENAI
        embedding = EmbeddingFactory.create(test_settings)
        
        assert isinstance(embedding, OpenAIEmbedding)
    
    def test_create_bedrock_embedding(self, test_settings):
        """Test creating Bedrock embedding."""
        test_settings.embedding_provider = EmbeddingProvider.BEDROCK
        embedding = EmbeddingFactory.create(test_settings)
        
        assert isinstance(embedding, BedrockEmbedding)
    
    def test_create_ollama_embedding(self, test_settings):
        """Test creating Ollama embedding."""
        test_settings.embedding_provider = EmbeddingProvider.OLLAMA
        embedding = EmbeddingFactory.create(test_settings)
        
        assert isinstance(embedding, OllamaEmbedding)
    
    def test_invalid_provider(self, test_settings):
        """Test invalid provider raises error."""
        test_settings.embedding_provider = "invalid"
        
        with pytest.raises(ValueError):
            EmbeddingFactory.create(test_settings)
