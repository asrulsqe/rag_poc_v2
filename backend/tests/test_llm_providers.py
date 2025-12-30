"""
Tests for LLM providers.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from langchain_core.messages import HumanMessage, AIMessage

from app.core.llm.base import BaseLLM
from app.core.llm.openai_provider import OpenAIProvider
from app.core.llm.claude_provider import ClaudeProvider
from app.core.llm.bedrock_provider import BedrockProvider
from app.core.llm.ollama_provider import OllamaProvider
from app.core.llm.factory import LLMFactory
from app.config import Settings, LLMProvider


class TestBaseLLM:
    """Tests for BaseLLM abstract class."""
    
    def test_base_llm_initialization(self):
        """Test that BaseLLM cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BaseLLM(model="test-model")


class TestOpenAIProvider:
    """Tests for OpenAI LLM provider."""
    
    def test_initialization(self):
        """Test OpenAI provider initialization."""
        provider = OpenAIProvider(
            model="gpt-4o",
            temperature=0.7,
            max_tokens=1000,
            api_key="test-key",
        )
        
        assert provider.model == "gpt-4o"
        assert provider.temperature == 0.7
        assert provider.max_tokens == 1000
        assert provider.api_key == "test-key"
    
    @pytest.mark.asyncio
    async def test_generate(self):
        """Test generate method."""
        provider = OpenAIProvider(
            model="gpt-4o",
            api_key="test-key",
        )
        
        # Mock the client
        mock_response = MagicMock()
        mock_response.content = "Test response"
        provider._client = MagicMock()
        provider._client.ainvoke = AsyncMock(return_value=mock_response)
        
        result = await provider.generate([HumanMessage(content="Hello")])
        
        assert result == "Test response"
        provider._client.ainvoke.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_generate_with_images(self):
        """Test generate_with_images method."""
        provider = OpenAIProvider(
            model="gpt-4o",
            api_key="test-key",
        )
        
        mock_response = MagicMock()
        mock_response.content = "Image analysis result"
        provider._client = MagicMock()
        provider._client.ainvoke = AsyncMock(return_value=mock_response)
        
        result = await provider.generate_with_images(
            prompt="Describe this image",
            image_urls=["https://example.com/image.jpg"],
        )
        
        assert result == "Image analysis result"


class TestClaudeProvider:
    """Tests for Claude LLM provider."""
    
    def test_initialization(self):
        """Test Claude provider initialization."""
        provider = ClaudeProvider(
            model="claude-3-5-sonnet",
            temperature=0.5,
            api_key="test-key",
        )
        
        assert provider.model == "claude-3-5-sonnet"
        assert provider.temperature == 0.5
        assert provider.api_key == "test-key"
    
    @pytest.mark.asyncio
    async def test_generate(self):
        """Test generate method."""
        provider = ClaudeProvider(
            model="claude-3-5-sonnet",
            api_key="test-key",
        )
        
        mock_response = MagicMock()
        mock_response.content = "Claude response"
        provider._client = MagicMock()
        provider._client.ainvoke = AsyncMock(return_value=mock_response)
        
        result = await provider.generate([HumanMessage(content="Hello")])
        
        assert result == "Claude response"


class TestBedrockProvider:
    """Tests for Bedrock LLM provider."""
    
    def test_initialization(self):
        """Test Bedrock provider initialization."""
        provider = BedrockProvider(
            model="anthropic.claude-3-sonnet",
            region_name="us-east-1",
        )
        
        assert provider.model == "anthropic.claude-3-sonnet"
        assert provider.region_name == "us-east-1"


class TestOllamaProvider:
    """Tests for Ollama LLM provider."""
    
    def test_initialization(self):
        """Test Ollama provider initialization."""
        provider = OllamaProvider(
            model="llama3.2",
            base_url="http://localhost:11434",
        )
        
        assert provider.model == "llama3.2"
        assert provider.base_url == "http://localhost:11434"
    
    @pytest.mark.asyncio
    async def test_generate(self):
        """Test generate method."""
        provider = OllamaProvider(model="llama3.2")
        
        mock_response = MagicMock()
        mock_response.content = "Ollama response"
        provider._client = MagicMock()
        provider._client.ainvoke = AsyncMock(return_value=mock_response)
        
        result = await provider.generate([HumanMessage(content="Hello")])
        
        assert result == "Ollama response"


class TestLLMFactory:
    """Tests for LLM factory."""
    
    def test_create_openai_provider(self, test_settings):
        """Test creating OpenAI provider."""
        test_settings.llm_provider = LLMProvider.OPENAI
        provider = LLMFactory.create(test_settings)
        
        assert isinstance(provider, OpenAIProvider)
    
    def test_create_claude_provider(self, test_settings):
        """Test creating Claude provider."""
        test_settings.llm_provider = LLMProvider.CLAUDE
        test_settings.anthropic_api_key = "test-key"
        provider = LLMFactory.create(test_settings)
        
        assert isinstance(provider, ClaudeProvider)
    
    def test_create_bedrock_provider(self, test_settings):
        """Test creating Bedrock provider."""
        test_settings.llm_provider = LLMProvider.BEDROCK
        provider = LLMFactory.create(test_settings)
        
        assert isinstance(provider, BedrockProvider)
    
    def test_create_ollama_provider(self, test_settings):
        """Test creating Ollama provider."""
        test_settings.llm_provider = LLMProvider.OLLAMA
        provider = LLMFactory.create(test_settings)
        
        assert isinstance(provider, OllamaProvider)
    
    def test_create_vision_provider(self, test_settings):
        """Test creating vision-enabled provider."""
        test_settings.vision_model = "gpt-4o"
        provider = LLMFactory.create(test_settings, vision=True)
        
        assert provider.model == "gpt-4o"
