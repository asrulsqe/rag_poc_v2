"""
Ollama embedding provider implementation.
"""

from typing import Any
from langchain_ollama import OllamaEmbeddings
from langchain_core.embeddings import Embeddings

from .base import BaseEmbedding


class OllamaEmbedding(BaseEmbedding):
    """Ollama embedding provider."""
    
    def __init__(
        self,
        model: str = "nomic-embed-text",
        dimension: int = 768,
        base_url: str = "http://localhost:11434",
        **kwargs: Any
    ):
        super().__init__(model, dimension, **kwargs)
        self.base_url = base_url
    
    def _create_client(self) -> Embeddings:
        """Create Ollama embeddings client."""
        return OllamaEmbeddings(
            model=self.model,
            base_url=self.base_url,
            **self._kwargs
        )
