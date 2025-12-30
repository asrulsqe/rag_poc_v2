"""
AWS Bedrock embedding provider implementation.
"""

from typing import Any, Optional
from langchain_aws import BedrockEmbeddings as LangchainBedrockEmbeddings
from langchain_core.embeddings import Embeddings

from .base import BaseEmbedding


class BedrockEmbedding(BaseEmbedding):
    """AWS Bedrock embedding provider."""
    
    def __init__(
        self,
        model: str = "amazon.titan-embed-text-v1",
        dimension: int = 1536,
        region_name: str = "us-east-1",
        aws_access_key_id: Optional[str] = None,
        aws_secret_access_key: Optional[str] = None,
        **kwargs: Any
    ):
        super().__init__(model, dimension, **kwargs)
        self.region_name = region_name
        self.aws_access_key_id = aws_access_key_id
        self.aws_secret_access_key = aws_secret_access_key
    
    def _create_client(self) -> Embeddings:
        """Create Bedrock embeddings client."""
        credentials = {}
        if self.aws_access_key_id and self.aws_secret_access_key:
            credentials = {
                "credentials_profile_name": None,
            }
        
        return LangchainBedrockEmbeddings(
            model_id=self.model,
            region_name=self.region_name,
            **credentials,
            **self._kwargs
        )
