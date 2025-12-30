"""
Qdrant vector database provider implementation.
"""

from typing import Any, Dict, List, Optional
from qdrant_client import QdrantClient, models
from qdrant_client.http.exceptions import UnexpectedResponse

from .base import BaseVectorDB, Document


class QdrantDB(BaseVectorDB):
    """Qdrant vector database provider."""
    
    def __init__(
        self,
        collection_name: str,
        dimension: int = 1536,
        host: str = "localhost",
        port: int = 6333,
        api_key: Optional[str] = None,
        grpc_port: int = 6334,
        **kwargs: Any
    ):
        super().__init__(collection_name, dimension, **kwargs)
        self.host = host
        self.port = port
        self.api_key = api_key
        self.grpc_port = grpc_port
        self._client: Optional[QdrantClient] = None
    
    async def connect(self) -> None:
        """Connect to Qdrant."""
        self._client = QdrantClient(
            host=self.host,
            port=self.port,
            api_key=self.api_key,
            prefer_grpc=True,
            grpc_port=self.grpc_port,
        )
    
    async def disconnect(self) -> None:
        """Disconnect from Qdrant."""
        if self._client:
            self._client.close()
            self._client = None
    
    async def create_collection(self) -> None:
        """Create the collection if it doesn't exist."""
        if not self._client:
            await self.connect()
        
        try:
            self._client.get_collection(self.collection_name)
        except (UnexpectedResponse, Exception):
            self._client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=self.dimension,
                    distance=models.Distance.COSINE,
                ),
            )
    
    async def delete_collection(self) -> None:
        """Delete the collection."""
        if not self._client:
            await self.connect()
        
        try:
            self._client.delete_collection(self.collection_name)
        except Exception:
            pass
    
    async def insert(self, documents: List[Document]) -> List[str]:
        """Insert documents into Qdrant."""
        if not self._client:
            await self.connect()
        
        await self.create_collection()
        
        points = [
            models.PointStruct(
                id=doc.id,
                vector=doc.embedding,
                payload={
                    "content": doc.content,
                    "metadata": doc.metadata,
                }
            )
            for doc in documents
        ]
        
        self._client.upsert(
            collection_name=self.collection_name,
            points=points,
        )
        
        return [doc.id for doc in documents]
    
    async def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        score_threshold: float = 0.0,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """Search for similar documents in Qdrant."""
        if not self._client:
            await self.connect()
        
        query_filter = None
        if filter_dict:
            must_conditions = []
            for key, value in filter_dict.items():
                must_conditions.append(
                    models.FieldCondition(
                        key=f"metadata.{key}",
                        match=models.MatchValue(value=value),
                    )
                )
            query_filter = models.Filter(must=must_conditions)
        
        results = self._client.query_points(
            collection_name=self.collection_name,
            query=query_embedding,
            limit=top_k,
            score_threshold=score_threshold,
            query_filter=query_filter,
        ).points
        
        return [
            Document(
                id=str(hit.id),
                content=hit.payload.get("content", ""),
                metadata=hit.payload.get("metadata", {}),
                score=hit.score,
            )
            for hit in results
        ]
    
    async def get(self, document_id: str) -> Optional[Document]:
        """Get a document by ID from Qdrant."""
        if not self._client:
            await self.connect()
        
        results = self._client.retrieve(
            collection_name=self.collection_name,
            ids=[document_id],
            with_payload=True,
            with_vectors=False,
        )
        
        if results:
            point = results[0]
            return Document(
                id=str(point.id),
                content=point.payload.get("content", ""),
                metadata=point.payload.get("metadata", {}),
            )
        return None
    
    async def update(self, document: Document) -> bool:
        """Update a document in Qdrant."""
        if not self._client:
            await self.connect()
        
        self._client.upsert(
            collection_name=self.collection_name,
            points=[
                models.PointStruct(
                    id=document.id,
                    vector=document.embedding,
                    payload={
                        "content": document.content,
                        "metadata": document.metadata,
                    }
                )
            ],
        )
        return True
    
    async def delete(self, document_id: str) -> bool:
        """Delete a document by ID from Qdrant."""
        if not self._client:
            await self.connect()
        
        self._client.delete(
            collection_name=self.collection_name,
            points_selector=models.PointIdsList(points=[document_id]),
        )
        return True
    
    async def list_all(self, limit: int = 100, offset: int = 0) -> List[Document]:
        """List all documents in Qdrant."""
        if not self._client:
            await self.connect()
        
        results, _ = self._client.scroll(
            collection_name=self.collection_name,
            limit=limit,
            offset=offset,
            with_payload=True,
            with_vectors=False,
        )
        
        return [
            Document(
                id=str(point.id),
                content=point.payload.get("content", ""),
                metadata=point.payload.get("metadata", {}),
            )
            for point in results
        ]
    
    async def count(self) -> int:
        """Count documents in Qdrant."""
        if not self._client:
            await self.connect()
        
        info = self._client.get_collection(self.collection_name)
        return info.points_count
