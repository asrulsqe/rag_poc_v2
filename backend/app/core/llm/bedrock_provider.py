"""
AWS Bedrock LLM provider implementation.
"""

from typing import Any, List, Optional
from langchain_aws import ChatBedrock
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage

from .base import BaseLLM


class BedrockProvider(BaseLLM):
    """AWS Bedrock LLM provider."""
    
    def __init__(
        self,
        model: str = "anthropic.claude-3-sonnet-20240229-v1:0",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        region_name: str = "us-east-1",
        aws_access_key_id: Optional[str] = None,
        aws_secret_access_key: Optional[str] = None,
        **kwargs: Any
    ):
        super().__init__(model, temperature, max_tokens, **kwargs)
        self.region_name = region_name
        self.aws_access_key_id = aws_access_key_id
        self.aws_secret_access_key = aws_secret_access_key
    
    def _create_client(self) -> BaseChatModel:
        """Create AWS Bedrock client."""
        credentials = {}
        if self.aws_access_key_id and self.aws_secret_access_key:
            credentials = {
                "aws_access_key_id": self.aws_access_key_id,
                "aws_secret_access_key": self.aws_secret_access_key,
            }
        
        return ChatBedrock(
            model_id=self.model,
            region_name=self.region_name,
            model_kwargs={
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
            },
            **credentials,
            **self._kwargs
        )
    
    async def generate_with_images(
        self,
        prompt: str,
        image_urls: List[str],
        **kwargs: Any
    ) -> str:
        """Generate a response from Bedrock with image inputs."""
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
