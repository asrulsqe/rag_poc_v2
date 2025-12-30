"""
Test fixtures and configuration.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from typing import List, Dict, Any
import os
import sys

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.config import Settings, LLMProvider, EmbeddingProvider, VectorDBProvider, LoggerType
from app.core.vector_db.base import Document


@pytest.fixture
def test_settings():
    """Create test settings."""
    return Settings(
        app_name="Test RAG System",
        app_version="0.0.1",
        debug=True,
        host="127.0.0.1",
        port=8000,
        llm_provider=LLMProvider.OPENAI,
        llm_model="gpt-4o-mini",
        llm_temperature=0.7,
        llm_max_tokens=1000,
        vision_model="gpt-4o-mini",
        openai_api_key="test-api-key",
        embedding_provider=EmbeddingProvider.OPENAI,
        embedding_model="text-embedding-3-small",
        embedding_dimension=1536,
        vector_db_provider=VectorDBProvider.QDRANT,
        vector_db_collection="test_collection",
        qdrant_host="localhost",
        qdrant_port=6333,
        logger_type=LoggerType.LOGURU,
        log_level="DEBUG",
        rag_top_k=3,
        rag_score_threshold=0.5,
    )


@pytest.fixture
def sample_documents():
    """Create sample documents for testing."""
    return [
        Document(
            id="doc-1",
            content="Machine learning is a subset of artificial intelligence.",
            metadata={"source": "textbook", "topic": "ML"},
            embedding=[0.1] * 1536,
        ),
        Document(
            id="doc-2",
            content="Python is a popular programming language for data science.",
            metadata={"source": "article", "topic": "Python"},
            embedding=[0.2] * 1536,
        ),
        Document(
            id="doc-3",
            content="Neural networks are inspired by biological neurons.",
            metadata={"source": "research", "topic": "Deep Learning"},
            embedding=[0.3] * 1536,
        ),
    ]


@pytest.fixture
def sample_embedding():
    """Create a sample embedding vector."""
    return [0.1] * 1536


@pytest.fixture
def mock_llm_response():
    """Mock LLM response."""
    return "This is a test response from the LLM."


@pytest.fixture
def mock_embedding_response():
    """Mock embedding response."""
    return [[0.1] * 1536]


@pytest.fixture
def mock_openai_client():
    """Create a mock OpenAI client."""
    mock = MagicMock()
    mock.ainvoke = AsyncMock(return_value=MagicMock(content="Test response"))
    return mock


@pytest.fixture
def mock_vector_db():
    """Create a mock vector database."""
    mock = MagicMock()
    mock.connect = AsyncMock()
    mock.disconnect = AsyncMock()
    mock.create_collection = AsyncMock()
    mock.insert = AsyncMock(return_value=["doc-1"])
    mock.search = AsyncMock(return_value=[])
    mock.get = AsyncMock(return_value=None)
    mock.update = AsyncMock(return_value=True)
    mock.delete = AsyncMock(return_value=True)
    mock.list_all = AsyncMock(return_value=[])
    mock.count = AsyncMock(return_value=0)
    return mock


@pytest.fixture
def mock_embedding():
    """Create a mock embedding provider."""
    mock = MagicMock()
    mock.embed_text = AsyncMock(return_value=[0.1] * 1536)
    mock.embed_texts = AsyncMock(return_value=[[0.1] * 1536])
    mock.embed_query = AsyncMock(return_value=[0.1] * 1536)
    return mock


@pytest.fixture
def mock_logger():
    """Create a mock logger."""
    mock = MagicMock()
    mock.info = MagicMock()
    mock.debug = MagicMock()
    mock.warning = MagicMock()
    mock.error = MagicMock()
    mock.exception = MagicMock()
    return mock
