"""
Base vector database provider abstract class.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from uuid import uuid4


@dataclass
class Document:
    """Document model for vector database storage."""
    id: str = field(default_factory=lambda: str(uuid4()))
    content: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    embedding: Optional[List[float]] = None
    score: Optional[float] = None


class BaseVectorDB(ABC):
    """Abstract base class for vector database providers."""
    
    def __init__(
        self,
        collection_name: str,
        dimension: int = 1536,
        **kwargs: Any
    ):
        self.collection_name = collection_name
        self.dimension = dimension
        self._kwargs = kwargs
    
    @abstractmethod
    async def connect(self) -> None:
        """Connect to the vector database."""
        pass
    
    @abstractmethod
    async def disconnect(self) -> None:
        """Disconnect from the vector database."""
        pass
    
    @abstractmethod
    async def create_collection(self) -> None:
        """Create the collection if it doesn't exist."""
        pass
    
    @abstractmethod
    async def delete_collection(self) -> None:
        """Delete the collection."""
        pass
    
    @abstractmethod
    async def insert(self, documents: List[Document]) -> List[str]:
        """
        Insert documents into the collection.
        
        Args:
            documents: List of documents to insert
        
        Returns:
            List of document IDs
        """
        pass
    
    @abstractmethod
    async def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        score_threshold: float = 0.0,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """
        Search for similar documents.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            score_threshold: Minimum similarity score
            filter_dict: Optional metadata filters
        
        Returns:
            List of matching documents with scores
        """
        pass
    
    @abstractmethod
    async def get(self, document_id: str) -> Optional[Document]:
        """
        Get a document by ID.
        
        Args:
            document_id: Document ID
        
        Returns:
            Document if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def update(self, document: Document) -> bool:
        """
        Update a document.
        
        Args:
            document: Document with updated data
        
        Returns:
            True if updated, False otherwise
        """
        pass
    
    @abstractmethod
    async def delete(self, document_id: str) -> bool:
        """
        Delete a document by ID.
        
        Args:
            document_id: Document ID
        
        Returns:
            True if deleted, False otherwise
        """
        pass
    
    @abstractmethod
    async def list_all(
        self,
        limit: int = 100,
        offset: int = 0
    ) -> List[Document]:
        """
        List all documents in the collection.
        
        Args:
            limit: Maximum number of documents to return
            offset: Number of documents to skip
        
        Returns:
            List of documents
        """
        pass
    
    @abstractmethod
    async def count(self) -> int:
        """
        Count documents in the collection.
        
        Returns:
            Number of documents
        """
        pass
