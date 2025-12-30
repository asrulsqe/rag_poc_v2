"""
Tests for vector database providers.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.core.vector_db.base import BaseVectorDB, Document
from app.core.vector_db.qdrant_db import QdrantDB
from app.core.vector_db.milvus_db import MilvusDB
from app.core.vector_db.pgvector_db import PgVectorDB
from app.core.vector_db.factory import VectorDBFactory
from app.config import Settings, VectorDBProvider


class TestDocument:
    """Tests for Document dataclass."""
    
    def test_document_creation(self):
        """Test document creation."""
        doc = Document(
            id="test-id",
            content="Test content",
            metadata={"key": "value"},
            embedding=[0.1] * 1536,
        )
        
        assert doc.id == "test-id"
        assert doc.content == "Test content"
        assert doc.metadata == {"key": "value"}
        assert len(doc.embedding) == 1536
    
    def test_document_default_values(self):
        """Test document default values."""
        doc = Document()
        
        assert doc.id is not None  # Auto-generated UUID
        assert doc.content == ""
        assert doc.metadata == {}
        assert doc.embedding is None
        assert doc.score is None
    
    def test_document_with_score(self):
        """Test document with similarity score."""
        doc = Document(
            id="test-id",
            content="Test",
            score=0.95,
        )
        
        assert doc.score == 0.95


class TestQdrantDB:
    """Tests for Qdrant vector database."""
    
    def test_initialization(self):
        """Test Qdrant DB initialization."""
        db = QdrantDB(
            collection_name="test_collection",
            dimension=1536,
            host="localhost",
            port=6333,
        )
        
        assert db.collection_name == "test_collection"
        assert db.dimension == 1536
        assert db.host == "localhost"
        assert db.port == 6333
    
    @pytest.mark.asyncio
    async def test_connect(self):
        """Test connect method."""
        db = QdrantDB(collection_name="test")
        
        with patch('app.core.vector_db.qdrant_db.QdrantClient') as mock_client:
            await db.connect()
            mock_client.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_insert(self, sample_documents):
        """Test insert method."""
        db = QdrantDB(collection_name="test")
        
        mock_client = MagicMock()
        mock_client.get_collection = MagicMock()
        mock_client.upsert = MagicMock()
        db._client = mock_client
        
        result = await db.insert(sample_documents)
        
        assert len(result) == 3
        assert result[0] == "doc-1"
    
    @pytest.mark.asyncio
    async def test_search(self, sample_embedding):
        """Test search method."""
        db = QdrantDB(collection_name="test")
        
        mock_hit = MagicMock()
        mock_hit.id = "doc-1"
        mock_hit.score = 0.9
        mock_hit.payload = {"content": "Test content", "metadata": {}}
        
        mock_client = MagicMock()
        mock_client.search = MagicMock(return_value=[mock_hit])
        db._client = mock_client
        
        results = await db.search(
            query_embedding=sample_embedding,
            top_k=5,
        )
        
        assert len(results) == 1
        assert results[0].id == "doc-1"
        assert results[0].score == 0.9
    
    @pytest.mark.asyncio
    async def test_get(self):
        """Test get method."""
        db = QdrantDB(collection_name="test")
        
        mock_point = MagicMock()
        mock_point.id = "doc-1"
        mock_point.payload = {"content": "Test", "metadata": {}}
        
        mock_client = MagicMock()
        mock_client.retrieve = MagicMock(return_value=[mock_point])
        db._client = mock_client
        
        result = await db.get("doc-1")
        
        assert result is not None
        assert result.id == "doc-1"
    
    @pytest.mark.asyncio
    async def test_delete(self):
        """Test delete method."""
        db = QdrantDB(collection_name="test")
        
        mock_client = MagicMock()
        mock_client.delete = MagicMock()
        db._client = mock_client
        
        result = await db.delete("doc-1")
        
        assert result is True
        mock_client.delete.assert_called_once()


class TestMilvusDB:
    """Tests for Milvus vector database."""
    
    def test_initialization(self):
        """Test Milvus DB initialization."""
        db = MilvusDB(
            collection_name="test_collection",
            dimension=1536,
            host="localhost",
            port=19530,
        )
        
        assert db.collection_name == "test_collection"
        assert db.dimension == 1536
        assert db.host == "localhost"
        assert db.port == 19530


class TestPgVectorDB:
    """Tests for PgVector database."""
    
    def test_initialization(self):
        """Test PgVector DB initialization."""
        db = PgVectorDB(
            collection_name="test_collection",
            dimension=1536,
            host="localhost",
            port=5432,
            user="postgres",
            password="password",
            database="test_db",
        )
        
        assert db.collection_name == "test_collection"
        assert db.dimension == 1536
        assert db.host == "localhost"
        assert db.port == 5432
        assert db.user == "postgres"
        assert db.database == "test_db"


class TestVectorDBFactory:
    """Tests for vector database factory."""
    
    def test_create_qdrant(self, test_settings):
        """Test creating Qdrant database."""
        test_settings.vector_db_provider = VectorDBProvider.QDRANT
        db = VectorDBFactory.create(test_settings)
        
        assert isinstance(db, QdrantDB)
    
    def test_create_milvus(self, test_settings):
        """Test creating Milvus database."""
        test_settings.vector_db_provider = VectorDBProvider.MILVUS
        db = VectorDBFactory.create(test_settings)
        
        assert isinstance(db, MilvusDB)
    
    def test_create_pgvector(self, test_settings):
        """Test creating PgVector database."""
        test_settings.vector_db_provider = VectorDBProvider.PGVECTOR
        db = VectorDBFactory.create(test_settings)
        
        assert isinstance(db, PgVectorDB)
    
    def test_invalid_provider(self, test_settings):
        """Test invalid provider raises error."""
        test_settings.vector_db_provider = "invalid"
        
        with pytest.raises(ValueError):
            VectorDBFactory.create(test_settings)
