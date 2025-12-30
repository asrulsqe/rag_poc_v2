"""
Anthropic Claude LLM provider implementation.
"""

from typing import Any, List, Optional
from langchain_anthropic import ChatAnthropic
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage

from .base import BaseLLM


class ClaudeProvider(BaseLLM):
    """Anthropic Claude LLM provider."""
    
    def __init__(
        self,
        model: str = "claude-3-5-sonnet-20241022",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        api_key: Optional[str] = None,
        **kwargs: Any
    ):
        super().__init__(model, temperature, max_tokens, **kwargs)
        self.api_key = api_key
    
    def _create_client(self) -> BaseChatModel:
        """Create Anthropic Claude client."""
        return ChatAnthropic(
            model=self.model,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            api_key=self.api_key,
            **self._kwargs
        )
    
    async def generate_with_images(
        self,
        prompt: str,
        image_urls: List[str],
        **kwargs: Any
    ) -> str:
        """Generate a response from Claude with image inputs."""
        content = []
        
        for url in image_urls:
            if url.startswith("data:"):
                # Parse base64 data URL
                media_type = url.split(";")[0].split(":")[1]
                base64_data = url.split(",")[1]
                content.append({
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": media_type,
                        "data": base64_data
                    }
                })
            elif url.startswith("http"):
                # URL image - Claude requires base64, so we'd need to download
                content.append({
                    "type": "image",
                    "source": {
                        "type": "url",
                        "url": url
                    }
                })
            else:
                # Assume it's base64 without prefix
                content.append({
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/jpeg",
                        "data": url
                    }
                })
        
        content.append({"type": "text", "text": prompt})
        
        message = HumanMessage(content=content)
        response = await self.client.ainvoke([message], **kwargs)
        return response.content
