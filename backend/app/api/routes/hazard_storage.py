"""
Hazard Storage API routes for vector database operations.
Store and search hazard analysis results for context retrieval.
"""

import json
from datetime import datetime
from typing import Optional, Dict, Any
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, status, Query
from app.models.requests import HazardStorageRequest, HazardSearchRequest
from app.models.responses import (
    HazardStorageResponse,
    HazardSearchResponse,
    HazardStatsResponse,
    HazardDocument,
)
from app.dependencies import get_logger, get_vector_db, get_embedding
from app.core.logging.base import BaseLogger
from app.core.vector_db.base import BaseVectorDB, Document
from app.core.embeddings.base import BaseEmbedding

router = APIRouter(prefix="/hazard-db", tags=["Hazard Storage"])

# Collection name for hazards
HAZARD_COLLECTION = "hazards"


def build_searchable_content(
    hazard_description: str,
    violation_type: Optional[str] = None,
    sub_violation: Optional[str] = None,
    tbc_topic: Optional[str] = None,
    tbc_description: Optional[str] = None,
    location: Optional[str] = None,
    risk_category: Optional[str] = None,
    quick_action: Optional[str] = None,
) -> str:
    """
    Build searchable content from hazard fields for embedding.
    Combines relevant text fields for semantic search.
    """
    parts = [hazard_description]
    
    if violation_type:
        parts.append(f"Jenis pelanggaran: {violation_type}")
    if sub_violation:
        parts.append(f"Sub-pelanggaran: {sub_violation}")
    if tbc_topic:
        parts.append(f"Kategori TBC: {tbc_topic}")
    if tbc_description:
        parts.append(f"Deskripsi TBC: {tbc_description}")
    if location:
        parts.append(f"Lokasi: {location}")
    if risk_category:
        parts.append(f"Tingkat risiko: {risk_category}")
    if quick_action:
        parts.append(f"Tindakan cepat: {quick_action}")
    
    return " | ".join(parts)


@router.post(
    "/store",
    response_model=HazardStorageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Store Hazard",
    description="Store a hazard analysis result in the vector database for future retrieval"
)
async def store_hazard(
    request: HazardStorageRequest,
    logger: BaseLogger = Depends(get_logger),
    vector_db: BaseVectorDB = Depends(get_vector_db),
    embedding: BaseEmbedding = Depends(get_embedding),
) -> HazardStorageResponse:
    """
    Store a hazard analysis result in the vector database.
    
    The hazard description and related fields are embedded for semantic search.
    All metadata is stored for filtering and retrieval.
    """
    logger.info(f"Storing hazard: {request.hazard_description[:100]}...")
    
    try:
        # Generate hazard ID (use provided or generate UUID)
        hazard_id = request.hazard_id or str(uuid4())
        
        # Build searchable content
        searchable_content = build_searchable_content(
            hazard_description=request.hazard_description,
            violation_type=request.violation_type,
            sub_violation=request.sub_violation,
            tbc_topic=request.tbc_topic,
            tbc_description=request.tbc_description,
            location=request.location,
            risk_category=request.risk_category,
            quick_action=request.quick_action,
        )
        
        # Generate embedding
        doc_embedding = await embedding.embed_text(searchable_content)
        
        # Build metadata
        metadata = {
            "type": "hazard",
            "hazard_description": request.hazard_description,
            "violation_type": request.violation_type,
            "sub_violation": request.sub_violation,
            "tbc_topic": request.tbc_topic,
            "tbc_description": request.tbc_description,
            "location": request.location,
            "risk_category": request.risk_category or "medium",
            "quick_action": request.quick_action,
            "observation_tool": request.observation_tool,
            "image_url": request.image_url,
            "created_at": datetime.utcnow().isoformat(),
        }
        
        # Add analysis result if provided (stored as JSON string)
        if request.analysis_result:
            metadata["analysis_result"] = json.dumps(request.analysis_result, ensure_ascii=False)
        
        # Add additional metadata
        if request.additional_metadata:
            metadata.update(request.additional_metadata)
        
        # Create document
        doc = Document(
            id=hazard_id,
            content=searchable_content,
            metadata=metadata,
            embedding=doc_embedding,
        )
        
        # Insert into vector DB
        await vector_db.connect()
        doc_ids = await vector_db.insert([doc])
        
        logger.info(f"Hazard stored with ID: {doc_ids[0]}")
        
        return HazardStorageResponse(
            success=True,
            message="Hazard stored successfully",
            hazard_id=doc_ids[0],
        )
        
    except Exception as e:
        logger.exception(f"Error storing hazard: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post(
    "/search",
    response_model=HazardSearchResponse,
    summary="Search Similar Hazards",
    description="Search for similar hazards in the vector database using semantic search"
)
async def search_hazards(
    request: HazardSearchRequest,
    logger: BaseLogger = Depends(get_logger),
    vector_db: BaseVectorDB = Depends(get_vector_db),
    embedding: BaseEmbedding = Depends(get_embedding),
) -> HazardSearchResponse:
    """
    Search for similar hazards using semantic search.
    
    The query text is embedded and compared against stored hazards.
    Results can be filtered by violation type, TBC topic, risk category, or location.
    """
    logger.info(f"Searching hazards: {request.query[:100]}...")
    
    try:
        # Generate query embedding
        query_embedding = await embedding.embed_text(request.query)
        
        # Build filter dict
        filter_dict: Dict[str, Any] = {"type": "hazard"}
        
        if request.filter_violation_type:
            filter_dict["violation_type"] = request.filter_violation_type
        if request.filter_tbc_topic:
            filter_dict["tbc_topic"] = request.filter_tbc_topic
        if request.filter_risk_category:
            filter_dict["risk_category"] = request.filter_risk_category
        
        # Search in vector DB
        await vector_db.connect()
        results = await vector_db.search(
            query_embedding=query_embedding,
            top_k=request.top_k,
            score_threshold=request.score_threshold,
            filter_dict=filter_dict if len(filter_dict) > 1 else None,
        )
        
        # Convert results to HazardDocument
        hazards = []
        for doc in results:
            # Apply location filter (partial match) if specified
            if request.filter_location:
                doc_location = doc.metadata.get("location", "")
                if request.filter_location.lower() not in doc_location.lower():
                    continue
            
            hazard = HazardDocument(
                id=doc.id,
                hazard_description=doc.metadata.get("hazard_description", doc.content),
                violation_type=doc.metadata.get("violation_type"),
                sub_violation=doc.metadata.get("sub_violation"),
                tbc_topic=doc.metadata.get("tbc_topic"),
                tbc_description=doc.metadata.get("tbc_description"),
                location=doc.metadata.get("location"),
                risk_category=doc.metadata.get("risk_category"),
                quick_action=doc.metadata.get("quick_action"),
                observation_tool=doc.metadata.get("observation_tool"),
                score=doc.score,
                created_at=doc.metadata.get("created_at"),
            )
            hazards.append(hazard)
        
        logger.info(f"Found {len(hazards)} similar hazards")
        
        return HazardSearchResponse(
            success=True,
            message=f"Found {len(hazards)} similar hazards",
            hazards=hazards,
            total=len(hazards),
        )
        
    except Exception as e:
        logger.exception(f"Error searching hazards: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get(
    "/search",
    response_model=HazardSearchResponse,
    summary="Search Hazards (GET)",
    description="Search for similar hazards using query parameters"
)
async def search_hazards_get(
    query: str = Query(..., description="Search query text"),
    top_k: int = Query(5, ge=1, le=50, description="Number of results"),
    score_threshold: float = Query(0.5, ge=0.0, le=1.0, description="Minimum score"),
    violation_type: Optional[str] = Query(None, description="Filter by violation type"),
    tbc_topic: Optional[str] = Query(None, description="Filter by TBC topic"),
    risk_category: Optional[str] = Query(None, description="Filter by risk category"),
    location: Optional[str] = Query(None, description="Filter by location"),
    logger: BaseLogger = Depends(get_logger),
    vector_db: BaseVectorDB = Depends(get_vector_db),
    embedding: BaseEmbedding = Depends(get_embedding),
) -> HazardSearchResponse:
    """GET endpoint for searching hazards with query parameters."""
    request = HazardSearchRequest(
        query=query,
        top_k=top_k,
        score_threshold=score_threshold,
        filter_violation_type=violation_type,
        filter_tbc_topic=tbc_topic,
        filter_risk_category=risk_category,
        filter_location=location,
    )
    return await search_hazards(request, logger, vector_db, embedding)


@router.get(
    "/{hazard_id}",
    response_model=HazardSearchResponse,
    summary="Get Hazard by ID",
    description="Retrieve a specific hazard by its ID"
)
async def get_hazard(
    hazard_id: str,
    logger: BaseLogger = Depends(get_logger),
    vector_db: BaseVectorDB = Depends(get_vector_db),
) -> HazardSearchResponse:
    """Get a specific hazard by ID."""
    logger.info(f"Getting hazard: {hazard_id}")
    
    try:
        await vector_db.connect()
        doc = await vector_db.get(hazard_id)
        
        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Hazard not found: {hazard_id}",
            )
        
        hazard = HazardDocument(
            id=doc.id,
            hazard_description=doc.metadata.get("hazard_description", doc.content),
            violation_type=doc.metadata.get("violation_type"),
            sub_violation=doc.metadata.get("sub_violation"),
            tbc_topic=doc.metadata.get("tbc_topic"),
            tbc_description=doc.metadata.get("tbc_description"),
            location=doc.metadata.get("location"),
            risk_category=doc.metadata.get("risk_category"),
            quick_action=doc.metadata.get("quick_action"),
            observation_tool=doc.metadata.get("observation_tool"),
            score=None,
            created_at=doc.metadata.get("created_at"),
        )
        
        return HazardSearchResponse(
            success=True,
            message="Hazard retrieved",
            hazards=[hazard],
            total=1,
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error getting hazard: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.delete(
    "/{hazard_id}",
    response_model=HazardStorageResponse,
    summary="Delete Hazard",
    description="Delete a hazard from the vector database"
)
async def delete_hazard(
    hazard_id: str,
    logger: BaseLogger = Depends(get_logger),
    vector_db: BaseVectorDB = Depends(get_vector_db),
) -> HazardStorageResponse:
    """Delete a hazard by ID."""
    logger.info(f"Deleting hazard: {hazard_id}")
    
    try:
        await vector_db.connect()
        deleted = await vector_db.delete(hazard_id)
        
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Hazard not found: {hazard_id}",
            )
        
        return HazardStorageResponse(
            success=True,
            message="Hazard deleted successfully",
            hazard_id=hazard_id,
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error deleting hazard: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post(
    "/store-from-analysis",
    response_model=HazardStorageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Store Hazard from Analysis Result",
    description="Automatically store hazard from a full analysis result JSON"
)
async def store_from_analysis(
    analysis_result: Dict[str, Any],
    hazard_description: str = Query(..., description="Hazard description"),
    violation_type: Optional[str] = Query(None, description="Violation type"),
    sub_violation: Optional[str] = Query(None, description="Sub-violation"),
    location: Optional[str] = Query(None, description="Location"),
    tbc_topic: Optional[str] = Query(None, description="TBC topic"),
    tbc_description: Optional[str] = Query(None, description="TBC description"),
    image_url: Optional[str] = Query(None, description="Image URL"),
    logger: BaseLogger = Depends(get_logger),
    vector_db: BaseVectorDB = Depends(get_vector_db),
    embedding: BaseEmbedding = Depends(get_embedding),
) -> HazardStorageResponse:
    """
    Store hazard directly from analysis result with automatic field extraction.
    """
    try:
        # Extract fields from analysis result
        initial_interp = analysis_result.get("initial_interpretation", {})
        comparison = analysis_result.get("comparison_result", {})
        analysis = analysis_result.get("analysis_result", {})
        
        # Get risk category from analysis
        risk_category = initial_interp.get("estimated_risk_category", "medium")
        
        # Get quick action from comparison
        quick_action = comparison.get("quick_action_check", {}).get("suggestions")
        
        # Get observation tool from comparison
        observation_tool = comparison.get("observation_tools_check", {}).get("suggestions")
        
        # Build storage request
        request = HazardStorageRequest(
            hazard_description=hazard_description,
            violation_type=violation_type,
            sub_violation=sub_violation,
            tbc_topic=tbc_topic,
            tbc_description=tbc_description,
            location=location,
            risk_category=risk_category,
            quick_action=quick_action,
            observation_tool=observation_tool,
            analysis_result=analysis_result,
            image_url=image_url,
        )
        
        return await store_hazard(request, logger, vector_db, embedding)
        
    except Exception as e:
        logger.exception(f"Error storing hazard from analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
