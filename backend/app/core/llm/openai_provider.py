"""
OpenAI LLM provider implementation.
"""

import base64
from typing import Any, List, Optional
from langchain_openai import ChatOpenAI
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage

from .base import BaseLLM


class OpenAIProvider(BaseLLM):
    """OpenAI LLM provider."""
    
    def __init__(
        self,
        model: str = "gpt-4o",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        **kwargs: Any
    ):
        super().__init__(model, temperature, max_tokens, **kwargs)
        self.api_key = api_key
        self.base_url = base_url
    
    def _create_client(self) -> BaseChatModel:
        """Create OpenAI client."""
        return ChatOpenAI(
            model=self.model,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            api_key=self.api_key,
            base_url=self.base_url,
            **self._kwargs
        )
    
    async def generate_with_images(
        self,
        prompt: str,
        image_urls: List[str],
        **kwargs: Any
    ) -> str:
        """Generate a response from OpenAI with image inputs."""
        content = [{"type": "text", "text": prompt}]
        
        for url in image_urls:
            if url.startswith("data:"):
                # Base64 encoded image
                content.append({
                    "type": "image_url",
                    "image_url": {"url": url}
                })
            elif url.startswith("http"):
                # URL image
                content.append({
                    "type": "image_url",
                    "image_url": {"url": url}
                })
            else:
                # Assume it's base64 without prefix
                content.append({
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{url}"}
                })
        
        message = HumanMessage(content=content)
        response = await self.client.ainvoke([message], **kwargs)
        return response.content
