"""
Embedding provider factory for dependency injection.
"""

from app.config import Settings, EmbeddingProvider
from .base import BaseEmbedding
from .openai_embeddings import OpenAIEmbedding
from .bedrock_embeddings import BedrockEmbedding
from .ollama_embeddings import OllamaEmbedding


class EmbeddingFactory:
    """Factory class for creating embedding providers."""
    
    @staticmethod
    def create(settings: Settings) -> BaseEmbedding:
        """
        Create an embedding provider based on settings.
        
        Args:
            settings: Application settings
        
        Returns:
            BaseEmbedding instance
        """
        provider = settings.embedding_provider
        
        if provider == EmbeddingProvider.OPENAI:
            return OpenAIEmbedding(
                model=settings.embedding_model,
                dimension=settings.embedding_dimension,
                api_key=settings.openai_api_key,
                base_url=settings.openai_base_url,
            )
        
        elif provider == EmbeddingProvider.BEDROCK:
            return BedrockEmbedding(
                model=settings.embedding_model,
                dimension=settings.embedding_dimension,
                region_name=settings.aws_region,
                aws_access_key_id=settings.aws_access_key_id,
                aws_secret_access_key=settings.aws_secret_access_key,
            )
        
        elif provider == EmbeddingProvider.OLLAMA:
            return OllamaEmbedding(
                model=settings.embedding_model,
                dimension=settings.embedding_dimension,
                base_url=settings.ollama_base_url,
            )
        
        else:
            raise ValueError(f"Unsupported embedding provider: {provider}")
