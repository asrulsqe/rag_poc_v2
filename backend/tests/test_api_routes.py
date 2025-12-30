"""
Tests for API routes.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.dependencies import (
    get_logger,
    get_vector_db,
    get_embedding,
    get_rag_graph,
)
from app.core.vector_db.base import Document


# Override dependencies for testing
@pytest.fixture
def mock_dependencies(mock_logger, mock_vector_db, mock_embedding):
    """Setup mock dependencies."""
    app.dependency_overrides[get_logger] = lambda: mock_logger
    app.dependency_overrides[get_vector_db] = lambda: mock_vector_db
    app.dependency_overrides[get_embedding] = lambda: mock_embedding
    
    yield
    
    app.dependency_overrides.clear()


@pytest.fixture
def test_client():
    """Create test client."""
    return TestClient(app)


class TestHealthRoutes:
    """Tests for health check routes."""
    
    def test_health_ping(self, test_client):
        """Test ping endpoint."""
        response = test_client.get("/api/v1/health/ping")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "pong"
    
    def test_health_check(self, test_client, mock_dependencies, mock_vector_db):
        """Test health check endpoint."""
        mock_vector_db.count = AsyncMock(return_value=10)
        
        response = test_client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "status" in data
        assert "components" in data


class TestDocumentRoutes:
    """Tests for document CRUD routes."""
    
    def test_create_document(self, test_client, mock_dependencies, mock_vector_db, mock_embedding):
        """Test document creation."""
        mock_vector_db.insert = AsyncMock(return_value=["doc-123"])
        
        response = test_client.post(
            "/api/v1/documents",
            json={
                "content": "Test document content",
                "metadata": {"source": "test"},
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["success"] is True
        assert len(data["document_ids"]) == 1
    
    def test_list_documents(self, test_client, mock_dependencies, mock_vector_db):
        """Test listing documents."""
        mock_vector_db.list_all = AsyncMock(return_value=[
            Document(id="doc-1", content="Content 1", metadata={}),
            Document(id="doc-2", content="Content 2", metadata={}),
        ])
        mock_vector_db.count = AsyncMock(return_value=2)
        
        response = test_client.get("/api/v1/documents")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["documents"]) == 2
    
    def test_get_document(self, test_client, mock_dependencies, mock_vector_db):
        """Test getting a document by ID."""
        mock_vector_db.get = AsyncMock(return_value=Document(
            id="doc-123",
            content="Test content",
            metadata={"source": "test"},
        ))
        
        response = test_client.get("/api/v1/documents/doc-123")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["document"]["id"] == "doc-123"
    
    def test_get_document_not_found(self, test_client, mock_dependencies, mock_vector_db):
        """Test getting a non-existent document."""
        mock_vector_db.get = AsyncMock(return_value=None)
        
        response = test_client.get("/api/v1/documents/nonexistent")
        
        assert response.status_code == 404
    
    def test_update_document(self, test_client, mock_dependencies, mock_vector_db, mock_embedding):
        """Test updating a document."""
        mock_vector_db.get = AsyncMock(return_value=Document(
            id="doc-123",
            content="Old content",
            metadata={},
            embedding=[0.1] * 1536,
        ))
        mock_vector_db.update = AsyncMock(return_value=True)
        
        response = test_client.put(
            "/api/v1/documents/doc-123",
            json={
                "content": "Updated content",
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
    
    def test_delete_document(self, test_client, mock_dependencies, mock_vector_db):
        """Test deleting a document."""
        mock_vector_db.get = AsyncMock(return_value=Document(
            id="doc-123",
            content="Content",
            metadata={},
        ))
        mock_vector_db.delete = AsyncMock(return_value=True)
        
        response = test_client.delete("/api/v1/documents/doc-123")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["deleted"] is True
    
    def test_search_documents(self, test_client, mock_dependencies, mock_vector_db, mock_embedding):
        """Test searching documents."""
        mock_vector_db.search = AsyncMock(return_value=[
            Document(id="doc-1", content="Match 1", metadata={}, score=0.9),
            Document(id="doc-2", content="Match 2", metadata={}, score=0.8),
        ])
        
        response = test_client.post(
            "/api/v1/documents/search",
            params={"query": "test query", "top_k": 5}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["documents"]) == 2


class TestRootEndpoint:
    """Tests for root endpoint."""
    
    def test_root(self, test_client):
        """Test root endpoint."""
        response = test_client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "version" in data
        assert "docs" in data
