"""
Milvus vector database provider implementation.
"""

from typing import Any, Dict, List, Optional
from pymilvus import (
    connections,
    Collection,
    FieldSchema,
    CollectionSchema,
    DataType,
    utility,
)

from .base import BaseVectorDB, Document


class MilvusDB(BaseVectorDB):
    """Milvus vector database provider."""
    
    def __init__(
        self,
        collection_name: str,
        dimension: int = 1536,
        host: str = "localhost",
        port: int = 19530,
        user: Optional[str] = None,
        password: Optional[str] = None,
        **kwargs: Any
    ):
        super().__init__(collection_name, dimension, **kwargs)
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self._collection: Optional[Collection] = None
        self._alias = "default"
    
    async def connect(self) -> None:
        """Connect to Milvus."""
        connect_params = {
            "alias": self._alias,
            "host": self.host,
            "port": self.port,
        }
        if self.user and self.password:
            connect_params["user"] = self.user
            connect_params["password"] = self.password
        
        connections.connect(**connect_params)
    
    async def disconnect(self) -> None:
        """Disconnect from Milvus."""
        connections.disconnect(self._alias)
    
    async def create_collection(self) -> None:
        """Create the collection if it doesn't exist."""
        if utility.has_collection(self.collection_name):
            self._collection = Collection(self.collection_name)
            self._collection.load()
            return
        
        fields = [
            FieldSchema(name="id", dtype=DataType.VARCHAR, is_primary=True, max_length=36),
            FieldSchema(name="content", dtype=DataType.VARCHAR, max_length=65535),
            FieldSchema(name="metadata", dtype=DataType.JSON),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=self.dimension),
        ]
        schema = CollectionSchema(fields=fields, description="RAG document collection")
        
        self._collection = Collection(
            name=self.collection_name,
            schema=schema,
        )
        
        # Create index for vector field
        index_params = {
            "metric_type": "COSINE",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 1024}
        }
        self._collection.create_index(field_name="embedding", index_params=index_params)
        self._collection.load()
    
    async def delete_collection(self) -> None:
        """Delete the collection."""
        if utility.has_collection(self.collection_name):
            utility.drop_collection(self.collection_name)
            self._collection = None
    
    async def insert(self, documents: List[Document]) -> List[str]:
        """Insert documents into Milvus."""
        if not self._collection:
            await self.create_collection()
        
        ids = [doc.id for doc in documents]
        contents = [doc.content for doc in documents]
        metadatas = [doc.metadata for doc in documents]
        embeddings = [doc.embedding for doc in documents]
        
        self._collection.insert([ids, contents, metadatas, embeddings])
        self._collection.flush()
        
        return ids
    
    async def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        score_threshold: float = 0.0,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """Search for similar documents in Milvus."""
        if not self._collection:
            await self.create_collection()
        
        search_params = {"metric_type": "COSINE", "params": {"nprobe": 10}}
        
        expr = None
        if filter_dict:
            conditions = []
            for key, value in filter_dict.items():
                if isinstance(value, str):
                    conditions.append(f'metadata["{key}"] == "{value}"')
                else:
                    conditions.append(f'metadata["{key}"] == {value}')
            expr = " and ".join(conditions) if conditions else None
        
        results = self._collection.search(
            data=[query_embedding],
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            expr=expr,
            output_fields=["id", "content", "metadata"],
        )
        
        documents = []
        for hits in results:
            for hit in hits:
                score = hit.score
                if score >= score_threshold:
                    documents.append(Document(
                        id=hit.entity.get("id"),
                        content=hit.entity.get("content"),
                        metadata=hit.entity.get("metadata", {}),
                        score=score,
                    ))
        
        return documents
    
    async def get(self, document_id: str) -> Optional[Document]:
        """Get a document by ID from Milvus."""
        if not self._collection:
            await self.create_collection()
        
        results = self._collection.query(
            expr=f'id == "{document_id}"',
            output_fields=["id", "content", "metadata"],
        )
        
        if results:
            return Document(
                id=results[0]["id"],
                content=results[0]["content"],
                metadata=results[0].get("metadata", {}),
            )
        return None
    
    async def update(self, document: Document) -> bool:
        """Update a document in Milvus (delete and re-insert)."""
        deleted = await self.delete(document.id)
        if deleted or True:  # Milvus might not find the doc but we still want to insert
            await self.insert([document])
            return True
        return False
    
    async def delete(self, document_id: str) -> bool:
        """Delete a document by ID from Milvus."""
        if not self._collection:
            await self.create_collection()
        
        self._collection.delete(expr=f'id == "{document_id}"')
        return True
    
    async def list_all(self, limit: int = 100, offset: int = 0) -> List[Document]:
        """List all documents in Milvus."""
        if not self._collection:
            await self.create_collection()
        
        results = self._collection.query(
            expr="id != ''",
            output_fields=["id", "content", "metadata"],
            limit=limit,
            offset=offset,
        )
        
        return [
            Document(
                id=r["id"],
                content=r["content"],
                metadata=r.get("metadata", {}),
            )
            for r in results
        ]
    
    async def count(self) -> int:
        """Count documents in Milvus."""
        if not self._collection:
            await self.create_collection()
        
        return self._collection.num_entities
