"""
Health check API routes.
"""

from fastapi import APIRouter, Depends
from app.models.responses import HealthResponse
from app.config import settings
from app.dependencies import get_logger, get_vector_db
from app.core.logging.base import BaseLogger
from app.core.vector_db.base import BaseVectorDB

router = APIRouter(prefix="/health", tags=["Health"])


@router.get(
    "",
    response_model=HealthResponse,
    summary="Health Check",
    description="Check the health status of the service and its components"
)
async def health_check(
    logger: BaseLogger = Depends(get_logger),
    vector_db: BaseVectorDB = Depends(get_vector_db),
) -> HealthResponse:
    """
    Perform a health check on the service.
    
    Returns:
        HealthResponse with status of all components
    """
    logger.info("Health check requested")
    
    components = {
        "llm": "configured",
        "embedding": "configured",
        "vector_db": "unknown",
        "logger": "active",
    }
    
    # Check vector DB connection
    try:
        await vector_db.connect()
        count = await vector_db.count()
        components["vector_db"] = f"connected (documents: {count})"
    except Exception as e:
        components["vector_db"] = f"error: {str(e)}"
        logger.error(f"Vector DB health check failed: {e}")
    
    overall_status = "healthy" if "error" not in components["vector_db"] else "degraded"
    
    return HealthResponse(
        success=True,
        message=f"Service is {overall_status}",
        status=overall_status,
        version=settings.app_version,
        components=components,
    )


@router.get(
    "/ping",
    summary="Ping",
    description="Simple ping endpoint to check if service is responding"
)
async def ping() -> dict:
    """Simple ping endpoint."""
    return {"success": True, "message": "pong"}
