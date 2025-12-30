"""
PgVector (PostgreSQL with pgvector extension) vector database provider implementation.
"""

from typing import Any, Dict, List, Optional
import json
import asyncpg

from .base import BaseVectorDB, Document


class PgVectorDB(BaseVectorDB):
    """PgVector (PostgreSQL) vector database provider."""
    
    def __init__(
        self,
        collection_name: str,
        dimension: int = 1536,
        host: str = "localhost",
        port: int = 5432,
        user: str = "postgres",
        password: str = "postgres",
        database: str = "rag_db",
        **kwargs: Any
    ):
        super().__init__(collection_name, dimension, **kwargs)
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
        self._pool: Optional[asyncpg.Pool] = None
    
    async def connect(self) -> None:
        """Connect to PostgreSQL."""
        self._pool = await asyncpg.create_pool(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
            database=self.database,
            min_size=1,
            max_size=10,
        )
        
        # Enable pgvector extension
        async with self._pool.acquire() as conn:
            await conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    
    async def disconnect(self) -> None:
        """Disconnect from PostgreSQL."""
        if self._pool:
            await self._pool.close()
            self._pool = None
    
    async def create_collection(self) -> None:
        """Create the collection table if it doesn't exist."""
        if not self._pool:
            await self.connect()
        
        async with self._pool.acquire() as conn:
            await conn.execute(f"""
                CREATE TABLE IF NOT EXISTS {self.collection_name} (
                    id VARCHAR(36) PRIMARY KEY,
                    content TEXT NOT NULL,
                    metadata JSONB DEFAULT '{{}}',
                    embedding vector({self.dimension})
                )
            """)
            
            # Create index for vector similarity search
            await conn.execute(f"""
                CREATE INDEX IF NOT EXISTS {self.collection_name}_embedding_idx 
                ON {self.collection_name} 
                USING ivfflat (embedding vector_cosine_ops)
                WITH (lists = 100)
            """)
    
    async def delete_collection(self) -> None:
        """Delete the collection table."""
        if not self._pool:
            await self.connect()
        
        async with self._pool.acquire() as conn:
            await conn.execute(f"DROP TABLE IF EXISTS {self.collection_name}")
    
    async def insert(self, documents: List[Document]) -> List[str]:
        """Insert documents into PostgreSQL."""
        if not self._pool:
            await self.connect()
        
        await self.create_collection()
        
        async with self._pool.acquire() as conn:
            for doc in documents:
                embedding_str = "[" + ",".join(map(str, doc.embedding)) + "]"
                await conn.execute(f"""
                    INSERT INTO {self.collection_name} (id, content, metadata, embedding)
                    VALUES ($1, $2, $3, $4::vector)
                    ON CONFLICT (id) DO UPDATE SET
                        content = EXCLUDED.content,
                        metadata = EXCLUDED.metadata,
                        embedding = EXCLUDED.embedding
                """, doc.id, doc.content, json.dumps(doc.metadata), embedding_str)
        
        return [doc.id for doc in documents]
    
    async def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        score_threshold: float = 0.0,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """Search for similar documents in PostgreSQL."""
        if not self._pool:
            await self.connect()
        
        embedding_str = "[" + ",".join(map(str, query_embedding)) + "]"
        
        where_clause = ""
        if filter_dict:
            conditions = []
            for key, value in filter_dict.items():
                if isinstance(value, str):
                    conditions.append(f"metadata->>'{key}' = '{value}'")
                else:
                    conditions.append(f"metadata->>'{key}' = '{value}'")
            if conditions:
                where_clause = "WHERE " + " AND ".join(conditions)
        
        async with self._pool.acquire() as conn:
            results = await conn.fetch(f"""
                SELECT 
                    id, 
                    content, 
                    metadata,
                    1 - (embedding <=> $1::vector) as score
                FROM {self.collection_name}
                {where_clause}
                ORDER BY embedding <=> $1::vector
                LIMIT $2
            """, embedding_str, top_k)
        
        documents = []
        for row in results:
            score = float(row["score"])
            if score >= score_threshold:
                documents.append(Document(
                    id=row["id"],
                    content=row["content"],
                    metadata=json.loads(row["metadata"]) if isinstance(row["metadata"], str) else dict(row["metadata"]),
                    score=score,
                ))
        
        return documents
    
    async def get(self, document_id: str) -> Optional[Document]:
        """Get a document by ID from PostgreSQL."""
        if not self._pool:
            await self.connect()
        
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(f"""
                SELECT id, content, metadata
                FROM {self.collection_name}
                WHERE id = $1
            """, document_id)
        
        if row:
            return Document(
                id=row["id"],
                content=row["content"],
                metadata=json.loads(row["metadata"]) if isinstance(row["metadata"], str) else dict(row["metadata"]),
            )
        return None
    
    async def update(self, document: Document) -> bool:
        """Update a document in PostgreSQL."""
        if not self._pool:
            await self.connect()
        
        embedding_str = "[" + ",".join(map(str, document.embedding)) + "]"
        
        async with self._pool.acquire() as conn:
            result = await conn.execute(f"""
                UPDATE {self.collection_name}
                SET content = $1, metadata = $2, embedding = $3::vector
                WHERE id = $4
            """, document.content, json.dumps(document.metadata), embedding_str, document.id)
        
        return "UPDATE" in result
    
    async def delete(self, document_id: str) -> bool:
        """Delete a document by ID from PostgreSQL."""
        if not self._pool:
            await self.connect()
        
        async with self._pool.acquire() as conn:
            result = await conn.execute(f"""
                DELETE FROM {self.collection_name}
                WHERE id = $1
            """, document_id)
        
        return "DELETE" in result
    
    async def list_all(self, limit: int = 100, offset: int = 0) -> List[Document]:
        """List all documents in PostgreSQL."""
        if not self._pool:
            await self.connect()
        
        async with self._pool.acquire() as conn:
            results = await conn.fetch(f"""
                SELECT id, content, metadata
                FROM {self.collection_name}
                ORDER BY id
                LIMIT $1 OFFSET $2
            """, limit, offset)
        
        return [
            Document(
                id=row["id"],
                content=row["content"],
                metadata=json.loads(row["metadata"]) if isinstance(row["metadata"], str) else dict(row["metadata"]),
            )
            for row in results
        ]
    
    async def count(self) -> int:
        """Count documents in PostgreSQL."""
        if not self._pool:
            await self.connect()
        
        async with self._pool.acquire() as conn:
            result = await conn.fetchval(f"""
                SELECT COUNT(*) FROM {self.collection_name}
            """)
        
        return result or 0
