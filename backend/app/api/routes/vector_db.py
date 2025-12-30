"""
Vector database CRUD API routes.
"""

from typing import Optional
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, status, Query
from app.models.requests import (
    DocumentCreateRequest,
    DocumentUpdateRequest,
    DocumentBulkCreateRequest,
)
from app.models.responses import (
    DocumentResponse,
    DocumentListResponse,
    DocumentCreateResponse,
    DocumentDeleteResponse,
    ErrorResponse,
    ContextDocument,
)
from app.dependencies import get_logger, get_vector_db, get_embedding
from app.core.logging.base import BaseLogger
from app.core.vector_db.base import BaseVectorDB, Document
from app.core.embeddings.base import BaseEmbedding

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post(
    "",
    response_model=DocumentCreateResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Create Document",
    description="Create a new document in the vector database"
)
async def create_document(
    request: DocumentCreateRequest,
    logger: BaseLogger = Depends(get_logger),
    vector_db: BaseVectorDB = Depends(get_vector_db),
    embedding: BaseEmbedding = Depends(get_embedding),
) -> DocumentCreateResponse:
    """
    Create a new document in the vector database.
    
    Args:
        request: Document creation request
    
    Returns:
        DocumentCreateResponse with created document ID
    """
    logger.info(f"Creating document with content length: {len(request.content)}")
    
    try:
        # Generate embedding
        doc_embedding = await embedding.embed_text(request.content)
        
        # Create document
        doc = Document(
            id=request.id or str(uuid4()),
            content=request.content,
            metadata=request.metadata or {},
            embedding=doc_embedding,
        )
        
        # Insert into vector DB
        await vector_db.connect()
        doc_ids = await vector_db.insert([doc])
        
        logger.info(f"Document created with ID: {doc_ids[0]}")
        
        return DocumentCreateResponse(
            success=True,
            message="Document created successfully",
            document_ids=doc_ids,
        )
        
    except Exception as e:
        logger.exception(f"Error creating document: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post(
    "/bulk",
    response_model=DocumentCreateResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Bulk Create Documents",
    description="Create multiple documents in the vector database"
)
async def bulk_create_documents(
    request: DocumentBulkCreateRequest,
    logger: BaseLogger = Depends(get_logger),
    vector_db: BaseVectorDB = Depends(get_vector_db),
    embedding: BaseEmbedding = Depends(get_embedding),
) -> DocumentCreateResponse:
    """
    Create multiple documents in the vector database.
    
    Args:
        request: Bulk document creation request
    
    Returns:
        DocumentCreateResponse with created document IDs
    """
    logger.info(f"Bulk creating {len(request.documents)} documents")
    
    try:
        # Generate embeddings for all documents
        contents = [doc.content for doc in request.documents]
        embeddings = await embedding.embed_texts(contents)
        
        # Create documents
        docs = [
            Document(
                id=doc.id or str(uuid4()),
                content=doc.content,
                metadata=doc.metadata or {},
                embedding=emb,
            )
            for doc, emb in zip(request.documents, embeddings)
        ]
        
        # Insert into vector DB
        await vector_db.connect()
        doc_ids = await vector_db.insert(docs)
        
        logger.info(f"Bulk created {len(doc_ids)} documents")
        
        return DocumentCreateResponse(
            success=True,
            message=f"{len(doc_ids)} documents created successfully",
            document_ids=doc_ids,
        )
        
    except Exception as e:
        logger.exception(f"Error bulk creating documents: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get(
    "",
    response_model=DocumentListResponse,
    responses={
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="List Documents",
    description="List all documents in the vector database with pagination"
)
async def list_documents(
    limit: int = Query(default=100, ge=1, le=1000, description="Maximum number of documents"),
    offset: int = Query(default=0, ge=0, description="Number of documents to skip"),
    logger: BaseLogger = Depends(get_logger),
    vector_db: BaseVectorDB = Depends(get_vector_db),
) -> DocumentListResponse:
    """
    List all documents in the vector database.
    
    Args:
        limit: Maximum number of documents to return
        offset: Number of documents to skip
    
    Returns:
        DocumentListResponse with list of documents
    """
    logger.info(f"Listing documents (limit: {limit}, offset: {offset})")
    
    try:
        await vector_db.connect()
        
        # Get documents
        documents = await vector_db.list_all(limit=limit, offset=offset)
        total = await vector_db.count()
        
        logger.info(f"Retrieved {len(documents)} documents (total: {total})")
        
        return DocumentListResponse(
            success=True,
            message=f"Retrieved {len(documents)} documents",
            documents=[
                ContextDocument(
                    id=doc.id,
                    content=doc.content,
                    metadata=doc.metadata,
                    score=doc.score,
                )
                for doc in documents
            ],
            total=total,
            limit=limit,
            offset=offset,
        )
        
    except Exception as e:
        logger.exception(f"Error listing documents: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get(
    "/{document_id}",
    response_model=DocumentResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Document not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Get Document",
    description="Get a specific document by ID"
)
async def get_document(
    document_id: str,
    logger: BaseLogger = Depends(get_logger),
    vector_db: BaseVectorDB = Depends(get_vector_db),
) -> DocumentResponse:
    """
    Get a document by ID.
    
    Args:
        document_id: Document ID
    
    Returns:
        DocumentResponse with document data
    """
    logger.info(f"Getting document: {document_id}")
    
    try:
        await vector_db.connect()
        document = await vector_db.get(document_id)
        
        if not document:
            logger.warning(f"Document not found: {document_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document not found: {document_id}",
            )
        
        logger.info(f"Document retrieved: {document_id}")
        
        return DocumentResponse(
            success=True,
            message="Document retrieved",
            document=ContextDocument(
                id=document.id,
                content=document.content,
                metadata=document.metadata,
                score=document.score,
            ),
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error getting document: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.put(
    "/{document_id}",
    response_model=DocumentResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Document not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Update Document",
    description="Update an existing document"
)
async def update_document(
    document_id: str,
    request: DocumentUpdateRequest,
    logger: BaseLogger = Depends(get_logger),
    vector_db: BaseVectorDB = Depends(get_vector_db),
    embedding: BaseEmbedding = Depends(get_embedding),
) -> DocumentResponse:
    """
    Update an existing document.
    
    Args:
        document_id: Document ID
        request: Document update request
    
    Returns:
        DocumentResponse with updated document data
    """
    logger.info(f"Updating document: {document_id}")
    
    try:
        await vector_db.connect()
        
        # Get existing document
        existing = await vector_db.get(document_id)
        if not existing:
            logger.warning(f"Document not found for update: {document_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document not found: {document_id}",
            )
        
        # Update fields
        new_content = request.content if request.content is not None else existing.content
        new_metadata = request.metadata if request.metadata is not None else existing.metadata
        
        # Generate new embedding if content changed
        if request.content is not None:
            new_embedding = await embedding.embed_text(new_content)
        else:
            new_embedding = existing.embedding
        
        # Create updated document
        updated_doc = Document(
            id=document_id,
            content=new_content,
            metadata=new_metadata,
            embedding=new_embedding,
        )
        
        # Update in vector DB
        await vector_db.update(updated_doc)
        
        logger.info(f"Document updated: {document_id}")
        
        return DocumentResponse(
            success=True,
            message="Document updated",
            document=ContextDocument(
                id=updated_doc.id,
                content=updated_doc.content,
                metadata=updated_doc.metadata,
            ),
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error updating document: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.delete(
    "/{document_id}",
    response_model=DocumentDeleteResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Document not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Delete Document",
    description="Delete a document by ID"
)
async def delete_document(
    document_id: str,
    logger: BaseLogger = Depends(get_logger),
    vector_db: BaseVectorDB = Depends(get_vector_db),
) -> DocumentDeleteResponse:
    """
    Delete a document by ID.
    
    Args:
        document_id: Document ID
    
    Returns:
        DocumentDeleteResponse with deletion status
    """
    logger.info(f"Deleting document: {document_id}")
    
    try:
        await vector_db.connect()
        
        # Check if document exists
        existing = await vector_db.get(document_id)
        if not existing:
            logger.warning(f"Document not found for deletion: {document_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document not found: {document_id}",
            )
        
        # Delete document
        deleted = await vector_db.delete(document_id)
        
        logger.info(f"Document deleted: {document_id}")
        
        return DocumentDeleteResponse(
            success=True,
            message="Document deleted",
            deleted=deleted,
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error deleting document: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post(
    "/search",
    response_model=DocumentListResponse,
    responses={
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Search Documents",
    description="Search documents by semantic similarity"
)
async def search_documents(
    query: str = Query(..., description="Search query"),
    top_k: int = Query(default=5, ge=1, le=100, description="Number of results"),
    score_threshold: float = Query(default=0.0, ge=0.0, le=1.0, description="Minimum score"),
    logger: BaseLogger = Depends(get_logger),
    vector_db: BaseVectorDB = Depends(get_vector_db),
    embedding: BaseEmbedding = Depends(get_embedding),
) -> DocumentListResponse:
    """
    Search documents by semantic similarity.
    
    Args:
        query: Search query
        top_k: Number of results to return
        score_threshold: Minimum similarity score
    
    Returns:
        DocumentListResponse with matching documents
    """
    logger.info(f"Searching documents with query: {query[:100]}...")
    
    try:
        await vector_db.connect()
        
        # Generate query embedding
        query_embedding = await embedding.embed_query(query)
        
        # Search vector DB
        documents = await vector_db.search(
            query_embedding=query_embedding,
            top_k=top_k,
            score_threshold=score_threshold,
        )
        
        logger.info(f"Search returned {len(documents)} documents")
        
        return DocumentListResponse(
            success=True,
            message=f"Found {len(documents)} documents",
            documents=[
                ContextDocument(
                    id=doc.id,
                    content=doc.content,
                    metadata=doc.metadata,
                    score=doc.score,
                )
                for doc in documents
            ],
            total=len(documents),
            limit=top_k,
            offset=0,
        )
        
    except Exception as e:
        logger.exception(f"Error searching documents: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
