"""
FastAPI RAG System Application.

This is the main entry point for the RAG system API.
"""

import time
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.dependencies import get_logger, get_vector_db, clear_caches
from app.api.routes import health, image_analysis, rag, vector_db, hazard_analysis, hazard_storage


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """Application lifespan handler."""
    logger = get_logger()
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    
    # Initialize vector database connection
    try:
        db = get_vector_db()
        await db.connect()
        await db.create_collection()
        logger.info("Vector database connected and collection created")
    except Exception as e:
        logger.error(f"Failed to initialize vector database: {e}")
    
    yield
    
    # Cleanup
    logger.info("Shutting down application")
    try:
        db = get_vector_db()
        await db.disconnect()
        logger.info("Vector database disconnected")
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")
    
    clear_caches()


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="""
    RAG (Retrieval-Augmented Generation) System API.
    
    This API provides:
    - Image analysis using Vision Language Models
    - RAG-based question answering with context retrieval
    - Document management (CRUD operations) in vector database
    - Health monitoring endpoints
    
    ## Features
    - Configurable LLM providers (OpenAI, Claude, Bedrock, Ollama)
    - Configurable embedding providers
    - Configurable vector databases (Milvus, Qdrant, PgVector)
    - LangGraph-based RAG pipeline
    """,
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests."""
    logger = get_logger()
    start_time = time.time()
    
    # Log request
    logger.info(f"Request: {request.method} {request.url.path}")
    
    try:
        response = await call_next(request)
        
        # Log response
        process_time = time.time() - start_time
        logger.info(
            f"Response: {request.method} {request.url.path} "
            f"- Status: {response.status_code} - Time: {process_time:.3f}s"
        )
        
        # Add process time header
        response.headers["X-Process-Time"] = str(process_time)
        
        return response
        
    except Exception as e:
        logger.exception(f"Error processing request: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Internal server error",
                "error": str(e),
            }
        )


# Include routers
app.include_router(health.router, prefix="/api/v1")
app.include_router(image_analysis.router, prefix="/api/v1")
app.include_router(rag.router, prefix="/api/v1")
app.include_router(vector_db.router, prefix="/api/v1")
app.include_router(hazard_analysis.router, prefix="/api/v1")
app.include_router(hazard_storage.router, prefix="/api/v1")


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "success": True,
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "docs": "/docs",
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
