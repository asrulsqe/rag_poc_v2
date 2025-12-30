"""
Base embedding provider abstract class.
"""

from abc import ABC, abstractmethod
from typing import Any, List, Optional
from langchain_core.embeddings import Embeddings


class BaseEmbedding(ABC):
    """Abstract base class for embedding providers."""
    
    def __init__(
        self,
        model: str,
        dimension: int = 1536,
        **kwargs: Any
    ):
        self.model = model
        self.dimension = dimension
        self._client: Optional[Embeddings] = None
        self._kwargs = kwargs
    
    @abstractmethod
    def _create_client(self) -> Embeddings:
        """Create and return the embedding client."""
        pass
    
    @property
    def client(self) -> Embeddings:
        """Get or create the embedding client."""
        if self._client is None:
            self._client = self._create_client()
        return self._client
    
    async def embed_text(self, text: str) -> List[float]:
        """Embed a single text."""
        embeddings = await self.embed_texts([text])
        return embeddings[0]
    
    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Embed multiple texts."""
        return await self.client.aembed_documents(texts)
    
    async def embed_query(self, query: str) -> List[float]:
        """Embed a query (may have different behavior than documents)."""
        return await self.client.aembed_query(query)
    
    def get_langchain_embeddings(self) -> Embeddings:
        """Get the underlying LangChain embeddings for use in chains."""
        return self.client
