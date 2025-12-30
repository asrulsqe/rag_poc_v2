"""
OpenAI embedding provider implementation.
"""

from typing import Any, Optional
from langchain_openai import OpenAIEmbeddings
from langchain_core.embeddings import Embeddings

from .base import BaseEmbedding


class OpenAIEmbedding(BaseEmbedding):
    """OpenAI embedding provider."""
    
    def __init__(
        self,
        model: str = "text-embedding-3-small",
        dimension: int = 1536,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        **kwargs: Any
    ):
        super().__init__(model, dimension, **kwargs)
        self.api_key = api_key
        self.base_url = base_url
    
    def _create_client(self) -> Embeddings:
        """Create OpenAI embeddings client."""
        return OpenAIEmbeddings(
            model=self.model,
            dimensions=self.dimension,
            api_key=self.api_key,
            base_url=self.base_url,
            **self._kwargs
        )
