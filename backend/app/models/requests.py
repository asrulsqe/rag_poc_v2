"""
Request models for API endpoints.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ImageAnalysisRequest(BaseModel):
    """Request model for image analysis."""
    prompt: str = Field(..., description="Analysis prompt for the image")
    image_urls: List[str] = Field(
        ..., 
        description="List of image URLs or base64 encoded images",
        min_length=1
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "Describe this image in detail",
                "image_urls": ["https://example.com/image.jpg"]
            }
        }


class RAGRequest(BaseModel):
    """Request model for RAG query."""
    query: str = Field(..., description="User query")
    image_urls: Optional[List[str]] = Field(
        default=None,
        description="Optional list of image URLs or base64 encoded images"
    )
    chat_history: Optional[List[Dict[str, str]]] = Field(
        default=None,
        description="Optional chat history with 'role' and 'content' keys"
    )
    top_k: Optional[int] = Field(
        default=None,
        description="Number of documents to retrieve",
        ge=1,
        le=100
    )
    score_threshold: Optional[float] = Field(
        default=None,
        description="Minimum similarity score threshold",
        ge=0.0,
        le=1.0
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What is machine learning?",
                "image_urls": None,
                "chat_history": [
                    {"role": "user", "content": "Hello"},
                    {"role": "assistant", "content": "Hi! How can I help you?"}
                ],
                "top_k": 5,
                "score_threshold": 0.7
            }
        }


class DocumentCreateRequest(BaseModel):
    """Request model for creating a document."""
    content: str = Field(..., description="Document content")
    metadata: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="Optional metadata for the document"
    )
    id: Optional[str] = Field(
        default=None,
        description="Optional document ID (auto-generated if not provided)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "content": "Machine learning is a subset of artificial intelligence...",
                "metadata": {
                    "source": "wikipedia",
                    "topic": "ML",
                    "date": "2024-01-01"
                }
            }
        }


class DocumentUpdateRequest(BaseModel):
    """Request model for updating a document."""
    content: Optional[str] = Field(
        default=None,
        description="Updated document content"
    )
    metadata: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Updated metadata for the document"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "content": "Updated content here...",
                "metadata": {
                    "source": "updated_source",
                    "last_modified": "2024-01-02"
                }
            }
        }


class DocumentBulkCreateRequest(BaseModel):
    """Request model for bulk creating documents."""
    documents: List[DocumentCreateRequest] = Field(
        ...,
        description="List of documents to create",
        min_length=1
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "documents": [
                    {
                        "content": "First document content...",
                        "metadata": {"source": "doc1"}
                    },
                    {
                        "content": "Second document content...",
                        "metadata": {"source": "doc2"}
                    }
                ]
            }
        }


class HazardAnalysisRequest(BaseModel):
    """Request model for hazard analysis with image comparison."""
    image_urls: List[str] = Field(
        ...,
        description="List of image URLs or base64 encoded images",
        min_length=1
    )
    hazard_description: Optional[str] = Field(
        default="No hazard description provided for comparison",
        description="Hazard description to compare with the image"
    )
    violation_description: Optional[str] = Field(
        default="No violation description provided for comparison",
        description="Violation description to compare with the image"
    )
    sub_violation_description: Optional[str] = Field(
        default="No sub-violation description provided for comparison",
        description="Sub-violation description to compare with the image"
    )
    quick_action_description: Optional[str] = Field(
        default="No quick action description provided",
        description="Quick action description to compare with the image"
    )
    observation_tools_description: Optional[str] = Field(
        default="No observation tools description provided",
        description="Observation tools description to compare with the image"
    )
    location_description: Optional[str] = Field(
        default="No location description provided",
        description="Location description to evaluate"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "image_urls": ["data:image/jpeg;base64,..."],
                "hazard_description": "Operator berdiri dekat bucket excavator aktif.",
                "violation_description": "Jarak aman operator tidak dijaga",
                "sub_violation_description": "Tidak ada spotter saat alat bergerak",
                "quick_action_description": "Segera hentikan pekerjaan dan evaluasi area.",
                "observation_tools_description": "Real Time - Kamera",
                "location_description": "Pit EFG, Front Dumping"
            }
        }


class HazardStorageRequest(BaseModel):
    """Request model for storing hazard analysis results in vector DB."""
    hazard_id: Optional[str] = Field(
        default=None,
        description="Optional custom ID for the hazard. Auto-generated if not provided."
    )
    hazard_description: str = Field(
        ...,
        description="Main hazard description text"
    )
    violation_type: Optional[str] = Field(
        default=None,
        description="Type of violation"
    )
    sub_violation: Optional[str] = Field(
        default=None,
        description="Sub-violation category"
    )
    tbc_topic: Optional[str] = Field(
        default=None,
        description="TBC (To Be Concerned) topic category"
    )
    tbc_description: Optional[str] = Field(
        default=None,
        description="TBC description"
    )
    location: Optional[str] = Field(
        default=None,
        description="Location where hazard was observed"
    )
    risk_category: Optional[str] = Field(
        default="medium",
        description="Risk category: low, medium, high"
    )
    quick_action: Optional[str] = Field(
        default=None,
        description="Recommended quick action"
    )
    observation_tool: Optional[str] = Field(
        default=None,
        description="Observation tool used"
    )
    analysis_result: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Full analysis result JSON from hazard analysis"
    )
    image_url: Optional[str] = Field(
        default=None,
        description="URL or reference to the hazard image"
    )
    additional_metadata: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Additional metadata to store"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "hazard_description": "Operator tidak menggunakan helm safety saat bekerja di area loading",
                "violation_type": "APD",
                "sub_violation": "Tidak menggunakan APD",
                "tbc_topic": "Deviasi penggunaan APD",
                "tbc_description": "Tidak menggunakan APD yang sesuai / benar / layak",
                "location": "Pit A, Loading Zone",
                "risk_category": "high",
                "quick_action": "STOP pekerjaan sampai temuan diperbaiki",
                "observation_tool": "Real Time - Kamera"
            }
        }


class HazardSearchRequest(BaseModel):
    """Request model for searching similar hazards."""
    query: str = Field(
        ...,
        description="Search query text to find similar hazards"
    )
    top_k: int = Field(
        default=5,
        description="Number of similar hazards to return",
        ge=1,
        le=50
    )
    score_threshold: float = Field(
        default=0.5,
        description="Minimum similarity score threshold",
        ge=0.0,
        le=1.0
    )
    filter_violation_type: Optional[str] = Field(
        default=None,
        description="Filter by violation type"
    )
    filter_tbc_topic: Optional[str] = Field(
        default=None,
        description="Filter by TBC topic"
    )
    filter_risk_category: Optional[str] = Field(
        default=None,
        description="Filter by risk category"
    )
    filter_location: Optional[str] = Field(
        default=None,
        description="Filter by location (partial match)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "Operator tidak menggunakan helm",
                "top_k": 5,
                "score_threshold": 0.5,
                "filter_violation_type": "APD"
            }
        }


class HazardLabelingRequest(BaseModel):
    """Request model for hazard labeling (benchmark format output)."""
    image_url: str = Field(
        ...,
        description="Image URL or base64 encoded image"
    )
    hazard_description: Optional[str] = Field(
        default=None,
        description="Optional hazard description from the original data"
    )
    site: Optional[str] = Field(
        default=None,
        description="Site name for context"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "image_url": "data:image/jpeg;base64,...",
                "hazard_description": "Tidak pake helmet saat standby kerja",
                "site": "MARINE"
            }
        }


class BatchHazardLabelingRequest(BaseModel):
    """Request model for batch hazard labeling from CSV-like data."""
    items: List[Dict[str, Any]] = Field(
        ...,
        description="List of items to process, each with image_url and optional metadata"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "image_url": "https://example.com/image1.jpg",
                        "hazard_description": "Tidak pake helmet saat standby kerja",
                        "site": "MARINE",
                        "tasklist": "7435974",
                        "kategori_tbc": "2. Deviasi penggunaan APD"
                    }
                ]
            }
        }
