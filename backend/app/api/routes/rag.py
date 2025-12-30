"""
RAG query API routes.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from app.models.requests import RAGRequest
from app.models.responses import RAGResponse, ErrorResponse, ContextDocument
from app.dependencies import get_logger, get_rag_graph
from app.core.logging.base import BaseLogger
from app.core.rag.graph import RAGGraph
from app.config import settings

router = APIRouter(prefix="/rag", tags=["RAG"])


@router.post(
    "/query",
    response_model=RAGResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="RAG Query",
    description="Query the RAG system with optional images and chat history"
)
async def rag_query(
    request: RAGRequest,
    logger: BaseLogger = Depends(get_logger),
    rag_graph: RAGGraph = Depends(get_rag_graph),
) -> RAGResponse:
    """
    Query the RAG system.
    
    The system will:
    1. Analyze any provided images using vision LLM
    2. Retrieve relevant context from the vector database
    3. Generate a response based on context, image analysis, and chat history
    
    Args:
        request: RAG query request
    
    Returns:
        RAGResponse with generated response and context
    """
    logger.info(f"RAG query received: {request.query[:100]}...")
    
    try:
        # Use request-specific settings or fall back to global settings
        top_k = request.top_k or settings.rag_top_k
        score_threshold = request.score_threshold or settings.rag_score_threshold
        
        # Update RAG graph settings if provided
        rag_graph.top_k = top_k
        rag_graph.score_threshold = score_threshold
        
        result = await rag_graph.invoke(
            query=request.query,
            image_urls=request.image_urls,
            chat_history=request.chat_history,
        )
        
        if result.get("error"):
            logger.error(f"RAG query failed: {result['error']}")
            # Return partial response with error
            return RAGResponse(
                success=False,
                message=f"RAG query completed with errors: {result['error']}",
                response=result.get("response"),
                image_analysis=result.get("image_analysis"),
                context_documents=[
                    ContextDocument(
                        id=doc["id"],
                        content=doc["content"],
                        metadata=doc["metadata"],
                        score=doc.get("score"),
                    )
                    for doc in result.get("context_documents", [])
                ],
            )
        
        logger.info(f"RAG query completed with {len(result.get('context_documents', []))} context documents")
        
        return RAGResponse(
            success=True,
            message="RAG query completed",
            response=result.get("response"),
            image_analysis=result.get("image_analysis"),
            context_documents=[
                ContextDocument(
                    id=doc["id"],
                    content=doc["content"],
                    metadata=doc["metadata"],
                    score=doc.get("score"),
                )
                for doc in result.get("context_documents", [])
            ],
        )
        
    except Exception as e:
        logger.exception(f"Unexpected error in RAG query: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post(
    "/chat",
    response_model=RAGResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="RAG Chat",
    description="Simple chat endpoint for conversational RAG queries"
)
async def rag_chat(
    request: RAGRequest,
    logger: BaseLogger = Depends(get_logger),
    rag_graph: RAGGraph = Depends(get_rag_graph),
) -> RAGResponse:
    """
    Simple chat endpoint that wraps the RAG query.
    
    This is an alias for /query but emphasizes chat-like interaction.
    
    Args:
        request: RAG query request
    
    Returns:
        RAGResponse with generated response
    """
    return await rag_query(request, logger, rag_graph)
