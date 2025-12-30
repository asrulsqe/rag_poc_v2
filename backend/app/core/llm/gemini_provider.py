"""
Google Gemini LLM provider implementation.
"""

import base64
from typing import Any, List, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage

from .base import BaseLLM


class GeminiProvider(BaseLLM):
    """Google Gemini LLM provider."""
    
    def __init__(
        self,
        model: str = "gemini-1.5-pro",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        api_key: Optional[str] = None,
        **kwargs: Any
    ):
        super().__init__(model, temperature, max_tokens, **kwargs)
        self.api_key = api_key
    
    def _create_client(self) -> BaseChatModel:
        """Create Gemini client."""
        return ChatGoogleGenerativeAI(
            model=self.model,
            temperature=self.temperature,
            max_output_tokens=self.max_tokens,
            google_api_key=self.api_key,
            **self._kwargs
        )
    
    async def generate_with_images(
        self,
        prompt: str,
        image_urls: List[str],
        **kwargs: Any
    ) -> str:
        """
        Generate a response from Gemini with image inputs.
        
        Gemini supports multimodal input with images via base64 or URLs.
        """
        content = [{"type": "text", "text": prompt}]
        
        for url in image_urls:
            if url.startswith("data:"):
                # Base64 encoded image with data URL prefix
                # Extract mime type and base64 data
                try:
                    header, base64_data = url.split(",", 1)
                    mime_type = header.split(":")[1].split(";")[0]
                except (ValueError, IndexError):
                    mime_type = "image/jpeg"
                    base64_data = url
                
                content.append({
                    "type": "image_url",
                    "image_url": {"url": url}
                })
            elif url.startswith("http"):
                # URL image - Gemini can handle direct URLs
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
