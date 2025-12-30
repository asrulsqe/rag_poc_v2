"""
Vector database provider factory for dependency injection.
"""

from app.config import Settings, VectorDBProvider
from .base import BaseVectorDB
from .milvus_db import MilvusDB
from .qdrant_db import QdrantDB
from .pgvector_db import PgVectorDB


class VectorDBFactory:
    """Factory class for creating vector database providers."""
    
    @staticmethod
    def create(settings: Settings) -> BaseVectorDB:
        """
        Create a vector database provider based on settings.
        
        Args:
            settings: Application settings
        
        Returns:
            BaseVectorDB instance
        """
        provider = settings.vector_db_provider
        
        if provider == VectorDBProvider.MILVUS:
            return MilvusDB(
                collection_name=settings.vector_db_collection,
                dimension=settings.embedding_dimension,
                host=settings.milvus_host,
                port=settings.milvus_port,
                user=settings.milvus_user,
                password=settings.milvus_password,
            )
        
        elif provider == VectorDBProvider.QDRANT:
            return QdrantDB(
                collection_name=settings.vector_db_collection,
                dimension=settings.embedding_dimension,
                host=settings.qdrant_host,
                port=settings.qdrant_port,
                api_key=settings.qdrant_api_key,
                grpc_port=settings.qdrant_grpc_port,
            )
        
        elif provider == VectorDBProvider.PGVECTOR:
            return PgVectorDB(
                collection_name=settings.vector_db_collection,
                dimension=settings.embedding_dimension,
                host=settings.postgres_host,
                port=settings.postgres_port,
                user=settings.postgres_user,
                password=settings.postgres_password,
                database=settings.postgres_db,
            )
        
        else:
            raise ValueError(f"Unsupported vector DB provider: {provider}")
