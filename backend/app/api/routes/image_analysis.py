"""
Image analysis API routes.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from app.models.requests import ImageAnalysisRequest
from app.models.responses import ImageAnalysisResponse, ErrorResponse
from app.dependencies import get_logger, get_rag_graph
from app.core.logging.base import BaseLogger
from app.core.rag.graph import RAGGraph

router = APIRouter(prefix="/image", tags=["Image Analysis"])


@router.post(
    "/analyze",
    response_model=ImageAnalysisResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Analyze Image",
    description="Analyze image(s) using vision language model"
)
async def analyze_image(
    request: ImageAnalysisRequest,
    logger: BaseLogger = Depends(get_logger),
    rag_graph: RAGGraph = Depends(get_rag_graph),
) -> ImageAnalysisResponse:
    """
    Analyze images using the configured vision language model.
    
    Args:
        request: Image analysis request with prompt and image URLs
    
    Returns:
        ImageAnalysisResponse with analysis result
    """
    logger.info(f"Image analysis requested with {len(request.image_urls)} image(s)")
    
    try:
        result = await rag_graph.analyze_image(
            prompt=request.prompt,
            image_urls=request.image_urls,
        )
        
        if result.get("error"):
            logger.error(f"Image analysis failed: {result['error']}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result["error"],
            )
        
        logger.info("Image analysis completed successfully")
        
        return ImageAnalysisResponse(
            success=True,
            message="Image analysis completed",
            analysis=result.get("analysis"),
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Unexpected error in image analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
