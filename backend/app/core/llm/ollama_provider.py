"""
Ollama LLM provider implementation.
"""

from typing import Any, List, Optional
from langchain_ollama import ChatOllama
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage

from .base import BaseLLM


class OllamaProvider(BaseLLM):
    """Ollama LLM provider."""
    
    def __init__(
        self,
        model: str = "llama3.2",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        base_url: str = "http://localhost:11434",
        **kwargs: Any
    ):
        super().__init__(model, temperature, max_tokens, **kwargs)
        self.base_url = base_url
    
    def _create_client(self) -> BaseChatModel:
        """Create Ollama client."""
        return ChatOllama(
            model=self.model,
            temperature=self.temperature,
            num_predict=self.max_tokens,
            base_url=self.base_url,
            **self._kwargs
        )
    
    async def generate_with_images(
        self,
        prompt: str,
        image_urls: List[str],
        **kwargs: Any
    ) -> str:
        """Generate a response from Ollama with image inputs (requires vision model like llava)."""
        content = [{"type": "text", "text": prompt}]
        
        for url in image_urls:
            if url.startswith("data:"):
                # Extract base64 data
                base64_data = url.split(",")[1] if "," in url else url
                content.append({
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{base64_data}"}
                })
            elif url.startswith("http"):
                content.append({
                    "type": "image_url",
                    "image_url": {"url": url}
                })
            else:
                content.append({
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{url}"}
                })
        
        message = HumanMessage(content=content)
        response = await self.client.ainvoke([message], **kwargs)
        return response.content
