"""
Tests for RAG graph.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock

from app.core.rag.graph import RAGGraph, RAGState
from app.core.vector_db.base import Document


class TestRAGGraph:
    """Tests for RAG graph."""
    
    @pytest.fixture
    def mock_llm(self):
        """Create mock LLM."""
        mock = MagicMock()
        mock.generate = AsyncMock(return_value="Test response")
        mock.generate_with_images = AsyncMock(return_value="Image analysis")
        mock.get_langchain_llm = MagicMock()
        return mock
    
    @pytest.fixture
    def mock_embedding_provider(self):
        """Create mock embedding provider."""
        mock = MagicMock()
        mock.embed_query = AsyncMock(return_value=[0.1] * 1536)
        return mock
    
    @pytest.fixture
    def mock_vector_db_provider(self):
        """Create mock vector DB provider."""
        mock = MagicMock()
        mock.search = AsyncMock(return_value=[
            Document(
                id="doc-1",
                content="Relevant context",
                metadata={"source": "test"},
                score=0.9,
            )
        ])
        return mock
    
    @pytest.fixture
    def rag_graph(self, mock_llm, mock_embedding_provider, mock_vector_db_provider):
        """Create RAG graph with mocks."""
        return RAGGraph(
            llm=mock_llm,
            embedding=mock_embedding_provider,
            vector_db=mock_vector_db_provider,
            vision_llm=mock_llm,
            top_k=5,
            score_threshold=0.5,
        )
    
    def test_initialization(self, rag_graph):
        """Test RAG graph initialization."""
        assert rag_graph.top_k == 5
        assert rag_graph.score_threshold == 0.5
    
    @pytest.mark.asyncio
    async def test_invoke_simple_query(self, rag_graph, mock_llm, mock_embedding_provider, mock_vector_db_provider):
        """Test simple query invocation."""
        result = await rag_graph.invoke(
            query="What is machine learning?",
        )
        
        assert result is not None
        assert "response" in result
        assert "context_documents" in result
        mock_embedding_provider.embed_query.assert_called_once()
        mock_vector_db_provider.search.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_invoke_with_images(self, rag_graph, mock_llm):
        """Test query with images."""
        result = await rag_graph.invoke(
            query="What is in this image?",
            image_urls=["https://example.com/image.jpg"],
        )
        
        assert result is not None
        assert "image_analysis" in result
        mock_llm.generate_with_images.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_invoke_with_chat_history(self, rag_graph):
        """Test query with chat history."""
        result = await rag_graph.invoke(
            query="Can you elaborate?",
            chat_history=[
                {"role": "user", "content": "What is ML?"},
                {"role": "assistant", "content": "ML is..."},
            ],
        )
        
        assert result is not None
    
    @pytest.mark.asyncio
    async def test_analyze_image(self, rag_graph, mock_llm):
        """Test image analysis."""
        result = await rag_graph.analyze_image(
            prompt="Describe this image",
            image_urls=["https://example.com/image.jpg"],
        )
        
        assert result is not None
        assert "analysis" in result
        assert result["analysis"] == "Image analysis"
    
    @pytest.mark.asyncio
    async def test_analyze_image_error(self, rag_graph, mock_llm):
        """Test image analysis error handling."""
        mock_llm.generate_with_images = AsyncMock(
            side_effect=Exception("API error")
        )
        
        result = await rag_graph.analyze_image(
            prompt="Describe this",
            image_urls=["invalid"],
        )
        
        assert result["error"] is not None
        assert result["analysis"] is None
    
    @pytest.mark.asyncio
    async def test_context_retrieval(self, rag_graph, mock_vector_db_provider):
        """Test context retrieval from vector DB."""
        result = await rag_graph.invoke(query="Test query")
        
        assert len(result["context_documents"]) > 0
        assert result["context_documents"][0]["id"] == "doc-1"
        assert result["context_documents"][0]["score"] == 0.9
    
    @pytest.mark.asyncio
    async def test_empty_context(self, rag_graph, mock_vector_db_provider):
        """Test handling of empty context."""
        mock_vector_db_provider.search = AsyncMock(return_value=[])
        
        result = await rag_graph.invoke(query="Unknown topic")
        
        assert result["context_documents"] == []


class TestRAGState:
    """Tests for RAG state."""
    
    def test_rag_state_structure(self):
        """Test RAG state has correct structure."""
        state: RAGState = {
            "query": "Test query",
            "image_analysis": None,
            "image_urls": [],
            "context_documents": [],
            "chat_history": [],
            "response": None,
            "error": None,
        }
        
        assert state["query"] == "Test query"
        assert state["image_analysis"] is None
        assert state["image_urls"] == []
        assert state["context_documents"] == []
        assert state["chat_history"] == []
        assert state["response"] is None
        assert state["error"] is None
