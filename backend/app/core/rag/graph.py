"""
RAG Graph implementation using LangGraph.
"""

from typing import Any, Dict, List, Optional, TypedDict
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END

from app.core.llm.base import BaseLLM
from app.core.embeddings.base import BaseEmbedding
from app.core.vector_db.base import BaseVectorDB, Document


class RAGState(TypedDict):
    """State for the RAG graph."""
    query: str
    image_analysis: Optional[str]
    image_urls: Optional[List[str]]
    context_documents: List[Document]
    chat_history: List[Dict[str, str]]
    response: Optional[str]
    error: Optional[str]


class RAGGraph:
    """RAG Graph implementation using LangGraph."""
    
    def __init__(
        self,
        llm: BaseLLM,
        embedding: BaseEmbedding,
        vector_db: BaseVectorDB,
        vision_llm: Optional[BaseLLM] = None,
        top_k: int = 5,
        score_threshold: float = 0.0,
    ):
        self.llm = llm
        self.embedding = embedding
        self.vector_db = vector_db
        self.vision_llm = vision_llm or llm
        self.top_k = top_k
        self.score_threshold = score_threshold
        self._graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the RAG graph."""
        workflow = StateGraph(RAGState)
        
        # Add nodes
        workflow.add_node("analyze_image", self._analyze_image_node)
        workflow.add_node("retrieve_context", self._retrieve_context_node)
        workflow.add_node("generate_response", self._generate_response_node)
        
        # Add edges
        workflow.set_entry_point("analyze_image")
        workflow.add_edge("analyze_image", "retrieve_context")
        workflow.add_edge("retrieve_context", "generate_response")
        workflow.add_edge("generate_response", END)
        
        return workflow.compile()
    
    async def _analyze_image_node(self, state: RAGState) -> RAGState:
        """Analyze images if provided."""
        image_urls = state.get("image_urls", [])
        
        if not image_urls:
            state["image_analysis"] = None
            return state
        
        try:
            analysis_prompt = f"""Analyze the provided image(s) in detail. 
Describe what you see, including:
- Main subjects and objects
- Text or labels visible
- Colors, patterns, and visual elements
- Any relevant context or meaning

User's query context: {state['query']}

Provide a comprehensive analysis that can be used to answer the user's question."""

            analysis = await self.vision_llm.generate_with_images(
                prompt=analysis_prompt,
                image_urls=image_urls,
            )
            state["image_analysis"] = analysis
        except Exception as e:
            state["image_analysis"] = f"Error analyzing image: {str(e)}"
        
        return state
    
    async def _retrieve_context_node(self, state: RAGState) -> RAGState:
        """Retrieve relevant context from vector database."""
        try:
            # Generate query embedding
            query_embedding = await self.embedding.embed_query(state["query"])
            
            # Search vector database
            documents = await self.vector_db.search(
                query_embedding=query_embedding,
                top_k=self.top_k,
                score_threshold=self.score_threshold,
            )
            
            state["context_documents"] = documents
        except Exception as e:
            state["context_documents"] = []
            state["error"] = f"Error retrieving context: {str(e)}"
        
        return state
    
    async def _generate_response_node(self, state: RAGState) -> RAGState:
        """Generate the final response."""
        try:
            # Build context string from documents
            context_parts = []
            for i, doc in enumerate(state["context_documents"], 1):
                context_parts.append(f"[Document {i}]\n{doc.content}")
            
            context_str = "\n\n".join(context_parts) if context_parts else "No relevant documents found."
            
            # Build image analysis context
            image_context = ""
            if state.get("image_analysis"):
                image_context = f"\n\n[Image Analysis]\n{state['image_analysis']}"
            
            # Build chat history
            messages = [
                SystemMessage(content=f"""You are a helpful AI assistant that answers questions based on the provided context.
Always base your answers on the given context and image analysis (if available).
If the context doesn't contain relevant information, say so clearly.
Provide accurate, helpful, and well-structured responses.

[Retrieved Context]
{context_str}{image_context}""")
            ]
            
            # Add chat history
            for msg in state.get("chat_history", []):
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                else:
                    messages.append(AIMessage(content=msg["content"]))
            
            # Add current query
            messages.append(HumanMessage(content=state["query"]))
            
            # Generate response
            response = await self.llm.generate(messages)
            state["response"] = response
            
        except Exception as e:
            state["error"] = f"Error generating response: {str(e)}"
            state["response"] = None
        
        return state
    
    async def invoke(
        self,
        query: str,
        image_urls: Optional[List[str]] = None,
        chat_history: Optional[List[Dict[str, str]]] = None,
    ) -> Dict[str, Any]:
        """
        Invoke the RAG graph.
        
        Args:
            query: User query
            image_urls: Optional list of image URLs or base64 data
            chat_history: Optional chat history
        
        Returns:
            Dictionary with response and metadata
        """
        initial_state: RAGState = {
            "query": query,
            "image_analysis": None,
            "image_urls": image_urls or [],
            "context_documents": [],
            "chat_history": chat_history or [],
            "response": None,
            "error": None,
        }
        
        result = await self._graph.ainvoke(initial_state)
        
        return {
            "response": result.get("response"),
            "image_analysis": result.get("image_analysis"),
            "context_documents": [
                {
                    "id": doc.id,
                    "content": doc.content,
                    "metadata": doc.metadata,
                    "score": doc.score,
                }
                for doc in result.get("context_documents", [])
            ],
            "error": result.get("error"),
        }
    
    async def analyze_image(
        self,
        prompt: str,
        image_urls: List[str],
    ) -> Dict[str, Any]:
        """
        Analyze images using the vision model.
        
        Args:
            prompt: Analysis prompt
            image_urls: List of image URLs or base64 data
        
        Returns:
            Dictionary with analysis result
        """
        try:
            analysis = await self.vision_llm.generate_with_images(
                prompt=prompt,
                image_urls=image_urls,
            )
            return {
                "analysis": analysis,
                "error": None,
            }
        except Exception as e:
            return {
                "analysis": None,
                "error": str(e),
            }
