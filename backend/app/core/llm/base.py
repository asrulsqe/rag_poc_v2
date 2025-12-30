"""
Base LLM provider abstract class.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage


class BaseLLM(ABC):
    """Abstract base class for LLM providers."""
    
    def __init__(
        self,
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs: Any
    ):
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._client: Optional[BaseChatModel] = None
        self._kwargs = kwargs
    
    @abstractmethod
    def _create_client(self) -> BaseChatModel:
        """Create and return the LLM client."""
        pass
    
    @property
    def client(self) -> BaseChatModel:
        """Get or create the LLM client."""
        if self._client is None:
            self._client = self._create_client()
        return self._client
    
    async def generate(
        self,
        messages: List[BaseMessage],
        **kwargs: Any
    ) -> str:
        """Generate a response from the LLM."""
        response = await self.client.ainvoke(messages, **kwargs)
        return response.content
    
    async def generate_with_images(
        self,
        prompt: str,
        image_urls: List[str],
        **kwargs: Any
    ) -> str:
        """Generate a response from the LLM with image inputs."""
        # Default implementation - subclasses can override
        raise NotImplementedError("Vision capabilities not supported by this provider")
    
    def get_langchain_llm(self) -> BaseChatModel:
        """Get the underlying LangChain LLM for use in chains/graphs."""
        return self.client
