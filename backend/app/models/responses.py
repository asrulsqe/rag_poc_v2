"""
Response models for API endpoints.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

from app.models.hazard_analysis import ExtractAndCompareHazard


class BaseResponse(BaseModel):
    """Base response model."""
    success: bool = Field(..., description="Whether the request was successful")
    message: str = Field(..., description="Response message")
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Response timestamp"
    )


class ErrorResponse(BaseResponse):
    """Error response model."""
    success: bool = False
    error_code: Optional[str] = Field(default=None, description="Error code")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Error details")


class HealthResponse(BaseResponse):
    """Health check response model."""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="Application version")
    components: Dict[str, str] = Field(
        default_factory=dict,
        description="Status of individual components"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Service is healthy",
                "timestamp": "2024-01-01T00:00:00Z",
                "status": "healthy",
                "version": "1.0.0",
                "components": {
                    "llm": "connected",
                    "vector_db": "connected",
                    "embedding": "ready"
                }
            }
        }


class ImageAnalysisResponse(BaseResponse):
    """Image analysis response model."""
    analysis: Optional[str] = Field(
        default=None,
        description="Image analysis result"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Image analysis completed",
                "timestamp": "2024-01-01T00:00:00Z",
                "analysis": "The image shows a diagram of a neural network..."
            }
        }


class ContextDocument(BaseModel):
    """Context document model."""
    id: str = Field(..., description="Document ID")
    content: str = Field(..., description="Document content")
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Document metadata"
    )
    score: Optional[float] = Field(
        default=None,
        description="Similarity score"
    )


class RAGResponse(BaseResponse):
    """RAG query response model."""
    response: Optional[str] = Field(
        default=None,
        description="Generated response"
    )
    image_analysis: Optional[str] = Field(
        default=None,
        description="Image analysis result (if images were provided)"
    )
    context_documents: List[ContextDocument] = Field(
        default_factory=list,
        description="Retrieved context documents"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "RAG query completed",
                "timestamp": "2024-01-01T00:00:00Z",
                "response": "Machine learning is a field of AI that...",
                "image_analysis": None,
                "context_documents": [
                    {
                        "id": "doc-123",
                        "content": "Machine learning overview...",
                        "metadata": {"source": "textbook"},
                        "score": 0.95
                    }
                ]
            }
        }


class DocumentResponse(BaseResponse):
    """Single document response model."""
    document: Optional[ContextDocument] = Field(
        default=None,
        description="Document data"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Document retrieved",
                "timestamp": "2024-01-01T00:00:00Z",
                "document": {
                    "id": "doc-123",
                    "content": "Document content...",
                    "metadata": {"source": "manual"}
                }
            }
        }


class DocumentListResponse(BaseResponse):
    """Document list response model."""
    documents: List[ContextDocument] = Field(
        default_factory=list,
        description="List of documents"
    )
    total: int = Field(default=0, description="Total document count")
    limit: int = Field(default=100, description="Page limit")
    offset: int = Field(default=0, description="Page offset")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Documents retrieved",
                "timestamp": "2024-01-01T00:00:00Z",
                "documents": [
                    {
                        "id": "doc-123",
                        "content": "First document...",
                        "metadata": {}
                    },
                    {
                        "id": "doc-456",
                        "content": "Second document...",
                        "metadata": {}
                    }
                ],
                "total": 100,
                "limit": 10,
                "offset": 0
            }
        }


class DocumentCreateResponse(BaseResponse):
    """Document creation response model."""
    document_ids: List[str] = Field(
        default_factory=list,
        description="Created document IDs"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Documents created",
                "timestamp": "2024-01-01T00:00:00Z",
                "document_ids": ["doc-123", "doc-456"]
            }
        }


class DocumentDeleteResponse(BaseResponse):
    """Document deletion response model."""
    deleted: bool = Field(..., description="Whether the document was deleted")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Document deleted",
                "timestamp": "2024-01-01T00:00:00Z",
                "deleted": True
            }
        }


class HazardAnalysisResponse(BaseResponse):
    """Hazard analysis response model following ExtractAndCompareHazard schema."""
    analysis: Optional[ExtractAndCompareHazard] = Field(
        default=None,
        description="Structured hazard analysis result"
    )
    raw_response: Optional[str] = Field(
        default=None,
        description="Raw LLM response (for debugging)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Hazard analysis completed",
                "timestamp": "2024-01-01T00:00:00Z",
                "analysis": {
                    "image_properties": {
                        "scale": "normal",
                        "source": "Handheld",
                        "lighting": "Daylight",
                        "image_quality": "Clear"
                    }
                },
                "raw_response": None
            }
        }


class HazardDocument(BaseModel):
    """Hazard document model for search results."""
    id: str = Field(..., description="Hazard document ID")
    hazard_description: str = Field(..., description="Hazard description")
    violation_type: Optional[str] = Field(default=None)
    sub_violation: Optional[str] = Field(default=None)
    tbc_topic: Optional[str] = Field(default=None)
    tbc_description: Optional[str] = Field(default=None)
    location: Optional[str] = Field(default=None)
    risk_category: Optional[str] = Field(default=None)
    quick_action: Optional[str] = Field(default=None)
    observation_tool: Optional[str] = Field(default=None)
    score: Optional[float] = Field(default=None, description="Similarity score")
    created_at: Optional[str] = Field(default=None)


class HazardStorageResponse(BaseResponse):
    """Response model for hazard storage operations."""
    hazard_id: Optional[str] = Field(
        default=None,
        description="ID of the stored hazard"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Hazard stored successfully",
                "timestamp": "2024-01-01T00:00:00Z",
                "hazard_id": "hzd-abc123"
            }
        }


class HazardSearchResponse(BaseResponse):
    """Response model for hazard search operations."""
    hazards: List[HazardDocument] = Field(
        default_factory=list,
        description="List of similar hazards found"
    )
    total: int = Field(default=0, description="Total matching hazards")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Found 3 similar hazards",
                "timestamp": "2024-01-01T00:00:00Z",
                "hazards": [
                    {
                        "id": "hzd-abc123",
                        "hazard_description": "Operator tidak menggunakan helm safety",
                        "violation_type": "APD",
                        "sub_violation": "Tidak menggunakan APD",
                        "tbc_topic": "Deviasi penggunaan APD",
                        "location": "Pit A",
                        "risk_category": "high",
                        "score": 0.95
                    }
                ],
                "total": 3
            }
        }


class HazardStatsResponse(BaseResponse):
    """Response model for hazard statistics."""
    total_hazards: int = Field(default=0, description="Total hazards stored")
    by_violation_type: Dict[str, int] = Field(
        default_factory=dict,
        description="Count by violation type"
    )
    by_tbc_topic: Dict[str, int] = Field(
        default_factory=dict,
        description="Count by TBC topic"
    )
    by_risk_category: Dict[str, int] = Field(
        default_factory=dict,
        description="Count by risk category"
    )
    by_location: Dict[str, int] = Field(
        default_factory=dict,
        description="Count by location"
    )


# === HAZARD LABELING MODELS (Benchmark Format) ===

class HazardLabelResult(BaseModel):
    """Hazard label result matching benchmark format."""
    topic: str = Field(..., description="TBC category topic")
    description: str = Field(..., description="Sub-description of the violation")
    reasoning: str = Field(..., description="Explanation of why this label was chosen")
    
    class Config:
        json_schema_extra = {
            "example": {
                "topic": "Deviasi penggunaan APD",
                "description": "Tidak menggunakan APD yang sesuai / benar / layak",
                "reasoning": "Berdasarkan hasil ekstraksi, terdapat potensi bahaya karena pekerja tidak menggunakan helm safety..."
            }
        }


class HazardExtractionResult(BaseModel):
    """Full extraction result from image analysis."""
    image_properties: Optional[Dict[str, Any]] = Field(default=None, description="Image properties")
    composition: Optional[Dict[str, Any]] = Field(default=None, description="Image composition")
    people_ppe: Optional[Dict[str, Any]] = Field(default=None, description="People and PPE detection")
    vehicles: Optional[List[Dict[str, Any]]] = Field(default=None, description="Vehicles detected")
    traffic_control: Optional[List[str]] = Field(default=None, description="Traffic control elements")
    access_infra: Optional[List[str]] = Field(default=None, description="Access infrastructure")
    environment: Optional[Dict[str, Any]] = Field(default=None, description="Environment details")
    initial_interpretation: Optional[Dict[str, Any]] = Field(default=None, description="Initial hazard interpretation")


class HazardLabelingResponse(BaseResponse):
    """Response for hazard labeling endpoint."""
    extraction_result: Optional[HazardExtractionResult] = Field(
        default=None,
        description="Raw extraction result from image"
    )
    label_result: Optional[HazardLabelResult] = Field(
        default=None,
        description="Hazard label in benchmark format"
    )
    raw_extraction: Optional[str] = Field(
        default=None,
        description="Raw JSON extraction string"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Hazard labeled successfully",
                "timestamp": "2024-01-01T00:00:00Z",
                "extraction_result": {
                    "image_properties": {"scale": "normal", "source": "Handheld"},
                    "people_ppe": {"person_count": 1, "ppe_equipment": {}},
                    "initial_interpretation": {
                        "brief_summary": "Worker without proper PPE",
                        "main_hazard_potentials": ["Head injury risk"]
                    }
                },
                "label_result": {
                    "topic": "Deviasi penggunaan APD",
                    "description": "Tidak menggunakan APD yang sesuai / benar / layak",
                    "reasoning": "Worker detected without safety helmet in hazardous area..."
                }
            }
        }


class BatchHazardLabelingItem(BaseModel):
    """Single item in batch labeling result."""
    row_index: int = Field(..., description="Row index from input")
    site: Optional[str] = Field(default=None, description="Site name")
    tasklist: Optional[str] = Field(default=None, description="Tasklist ID")
    original_kategori_tbc: Optional[str] = Field(default=None, description="Original TBC category")
    original_deskripsi: Optional[str] = Field(default=None, description="Original description")
    extraction_result: Optional[str] = Field(default=None, description="JSON extraction result")
    label_result: Optional[HazardLabelResult] = Field(default=None, description="Predicted label")
    error: Optional[str] = Field(default=None, description="Error message if failed")


class BatchHazardLabelingResponse(BaseResponse):
    """Response for batch hazard labeling."""
    results: List[BatchHazardLabelingItem] = Field(
        default_factory=list,
        description="List of labeling results"
    )
    total_processed: int = Field(default=0, description="Total items processed")
    successful: int = Field(default=0, description="Successful labelings")
    failed: int = Field(default=0, description="Failed labelings")

