"""
Tests for request and response models.
"""

import pytest
from datetime import datetime

from app.models.requests import (
    ImageAnalysisRequest,
    RAGRequest,
    DocumentCreateRequest,
    DocumentUpdateRequest,
    DocumentBulkCreateRequest,
)
from app.models.responses import (
    BaseResponse,
    HealthResponse,
    ImageAnalysisResponse,
    RAGResponse,
    DocumentResponse,
    DocumentListResponse,
    DocumentCreateResponse,
    DocumentDeleteResponse,
    ErrorResponse,
    ContextDocument,
)


class TestRequestModels:
    """Tests for request models."""
    
    def test_image_analysis_request(self):
        """Test ImageAnalysisRequest model."""
        request = ImageAnalysisRequest(
            prompt="Describe this image",
            image_urls=["https://example.com/image.jpg"],
        )
        
        assert request.prompt == "Describe this image"
        assert len(request.image_urls) == 1
    
    def test_image_analysis_request_validation(self):
        """Test ImageAnalysisRequest validation."""
        with pytest.raises(ValueError):
            ImageAnalysisRequest(
                prompt="Test",
                image_urls=[],  # Should fail - empty list
            )
    
    def test_rag_request(self):
        """Test RAGRequest model."""
        request = RAGRequest(
            query="What is machine learning?",
            top_k=5,
            score_threshold=0.7,
        )
        
        assert request.query == "What is machine learning?"
        assert request.top_k == 5
        assert request.score_threshold == 0.7
        assert request.image_urls is None
        assert request.chat_history is None
    
    def test_rag_request_with_images(self):
        """Test RAGRequest with images."""
        request = RAGRequest(
            query="What is this?",
            image_urls=["data:image/jpeg;base64,/9j/..."],
        )
        
        assert len(request.image_urls) == 1
    
    def test_rag_request_with_chat_history(self):
        """Test RAGRequest with chat history."""
        request = RAGRequest(
            query="Continue",
            chat_history=[
                {"role": "user", "content": "Hello"},
                {"role": "assistant", "content": "Hi!"},
            ],
        )
        
        assert len(request.chat_history) == 2
    
    def test_document_create_request(self):
        """Test DocumentCreateRequest model."""
        request = DocumentCreateRequest(
            content="Test content",
            metadata={"source": "test"},
        )
        
        assert request.content == "Test content"
        assert request.metadata == {"source": "test"}
        assert request.id is None
    
    def test_document_create_request_with_id(self):
        """Test DocumentCreateRequest with custom ID."""
        request = DocumentCreateRequest(
            id="custom-id",
            content="Test content",
        )
        
        assert request.id == "custom-id"
    
    def test_document_update_request(self):
        """Test DocumentUpdateRequest model."""
        request = DocumentUpdateRequest(
            content="Updated content",
            metadata={"updated": True},
        )
        
        assert request.content == "Updated content"
        assert request.metadata == {"updated": True}
    
    def test_document_bulk_create_request(self):
        """Test DocumentBulkCreateRequest model."""
        request = DocumentBulkCreateRequest(
            documents=[
                DocumentCreateRequest(content="Doc 1"),
                DocumentCreateRequest(content="Doc 2"),
            ]
        )
        
        assert len(request.documents) == 2


class TestResponseModels:
    """Tests for response models."""
    
    def test_base_response(self):
        """Test BaseResponse model."""
        response = BaseResponse(
            success=True,
            message="Test message",
        )
        
        assert response.success is True
        assert response.message == "Test message"
        assert response.timestamp is not None
    
    def test_error_response(self):
        """Test ErrorResponse model."""
        response = ErrorResponse(
            message="Error occurred",
            error_code="ERR001",
            details={"field": "value"},
        )
        
        assert response.success is False
        assert response.error_code == "ERR001"
    
    def test_health_response(self):
        """Test HealthResponse model."""
        response = HealthResponse(
            success=True,
            message="Service healthy",
            status="healthy",
            version="1.0.0",
            components={"llm": "connected", "vector_db": "connected"},
        )
        
        assert response.status == "healthy"
        assert response.version == "1.0.0"
        assert len(response.components) == 2
    
    def test_image_analysis_response(self):
        """Test ImageAnalysisResponse model."""
        response = ImageAnalysisResponse(
            success=True,
            message="Analysis complete",
            analysis="The image shows a cat.",
        )
        
        assert response.analysis == "The image shows a cat."
    
    def test_context_document(self):
        """Test ContextDocument model."""
        doc = ContextDocument(
            id="doc-1",
            content="Test content",
            metadata={"source": "test"},
            score=0.95,
        )
        
        assert doc.id == "doc-1"
        assert doc.score == 0.95
    
    def test_rag_response(self):
        """Test RAGResponse model."""
        response = RAGResponse(
            success=True,
            message="RAG complete",
            response="Here is the answer...",
            image_analysis="Image shows...",
            context_documents=[
                ContextDocument(
                    id="doc-1",
                    content="Context",
                    metadata={},
                    score=0.9,
                )
            ],
        )
        
        assert response.response == "Here is the answer..."
        assert len(response.context_documents) == 1
    
    def test_document_response(self):
        """Test DocumentResponse model."""
        response = DocumentResponse(
            success=True,
            message="Document retrieved",
            document=ContextDocument(
                id="doc-1",
                content="Content",
                metadata={},
            ),
        )
        
        assert response.document.id == "doc-1"
    
    def test_document_list_response(self):
        """Test DocumentListResponse model."""
        response = DocumentListResponse(
            success=True,
            message="Documents retrieved",
            documents=[
                ContextDocument(id="doc-1", content="1", metadata={}),
                ContextDocument(id="doc-2", content="2", metadata={}),
            ],
            total=100,
            limit=10,
            offset=0,
        )
        
        assert len(response.documents) == 2
        assert response.total == 100
    
    def test_document_create_response(self):
        """Test DocumentCreateResponse model."""
        response = DocumentCreateResponse(
            success=True,
            message="Documents created",
            document_ids=["doc-1", "doc-2"],
        )
        
        assert len(response.document_ids) == 2
    
    def test_document_delete_response(self):
        """Test DocumentDeleteResponse model."""
        response = DocumentDeleteResponse(
            success=True,
            message="Document deleted",
            deleted=True,
        )
        
        assert response.deleted is True
