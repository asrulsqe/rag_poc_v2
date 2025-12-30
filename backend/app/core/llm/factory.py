"""
LLM provider factory for dependency injection.
"""

from typing import Optional

from app.config import Settings, LLMProvider
from .base import BaseLLM
from .openai_provider import OpenAIProvider
from .claude_provider import ClaudeProvider
from .bedrock_provider import BedrockProvider
from .ollama_provider import OllamaProvider
from .gemini_provider import GeminiProvider


class LLMFactory:
    """Factory class for creating LLM providers."""
    
    @staticmethod
    def create(settings: Settings, vision: bool = False) -> BaseLLM:
        """
        Create an LLM provider based on settings.
        
        Args:
            settings: Application settings
            vision: Whether to use vision model configuration
        
        Returns:
            BaseLLM instance
        """
        provider = settings.llm_provider
        model = settings.vision_model if vision else settings.llm_model
        
        if provider == LLMProvider.OPENAI:
            return OpenAIProvider(
                model=model,
                temperature=settings.llm_temperature,
                max_tokens=settings.llm_max_tokens,
                api_key=settings.openai_api_key,
                base_url=settings.openai_base_url,
            )
        
        elif provider == LLMProvider.CLAUDE:
            return ClaudeProvider(
                model=model,
                temperature=settings.llm_temperature,
                max_tokens=settings.llm_max_tokens,
                api_key=settings.anthropic_api_key,
            )
        
        elif provider == LLMProvider.BEDROCK:
            return BedrockProvider(
                model=settings.bedrock_model_id,
                temperature=settings.llm_temperature,
                max_tokens=settings.llm_max_tokens,
                region_name=settings.aws_region,
                aws_access_key_id=settings.aws_access_key_id,
                aws_secret_access_key=settings.aws_secret_access_key,
            )
        
        elif provider == LLMProvider.OLLAMA:
            return OllamaProvider(
                model=model if model else settings.ollama_model,
                temperature=settings.llm_temperature,
                max_tokens=settings.llm_max_tokens,
                base_url=settings.ollama_base_url,
            )
        
        elif provider == LLMProvider.GEMINI:
            return GeminiProvider(
                model=model if model else settings.gemini_model,
                temperature=settings.llm_temperature,
                max_tokens=settings.llm_max_tokens,
                api_key=settings.google_api_key,
            )
        
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
