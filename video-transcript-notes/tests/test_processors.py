"""Tests for processor modules."""

import pytest
from unittest.mock import MagicMock, patch
from functools import lru_cache

from src.processors.ollama_client import OllamaClient, TranscriptProcessor


@pytest.mark.unit
class TestOllamaClient:
    """Tests for Ollama client."""

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_init_with_defaults(self, mock_session):
        """Test client initialization with default values."""
        client = OllamaClient()

        assert client.base_url == "http://localhost:11434"
        assert client.model == "qwen3:8b"
        assert client.timeout == 120

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_init_with_custom_values(self, mock_session):
        """Test client initialization with custom values."""
        client = OllamaClient(
            base_url="http://custom:11434",
            model="llama3.2",
            timeout=60
        )

        assert client.base_url == "http://custom:11434"
        assert client.model == "llama3.2"
        assert client.timeout == 60

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_check_connection_success(self, mock_session):
        """Test successful connection check."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_session.get.return_value = mock_response

        client = OllamaClient()
        assert client.check_connection() is True

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_check_connection_failure(self, mock_session):
        """Test failed connection check."""
        from requests.exceptions import RequestException
        mock_session.get.side_effect = RequestException()

        client = OllamaClient()
        assert client.check_connection() is False

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_list_models(self, mock_session):
        """Test listing available models."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "models": [
                {"name": "qwen3:8b"},
                {"name": "llama3.2"},
                {"name": "phi3"}
            ]
        }
        mock_session.get.return_value = mock_response

        # Clear cache first
        if hasattr(OllamaClient.list_models, "cache_clear"):
            OllamaClient.list_models.cache_clear()

        client = OllamaClient()
        models = client.list_models()

        assert len(models) == 3
        assert "qwen3:8b" in models
        assert "llama3.2" in models
        assert "phi3" in models

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_generate(self, mock_session):
        """Test text generation."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "response": "This is a generated response."
        }
        mock_session.post.return_value = mock_response

        client = OllamaClient()
        response = client.generate("Test prompt")

        assert response == "This is a generated response."

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_generate_with_system_prompt(self, mock_session):
        """Test text generation with system prompt."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"response": "Response"}
        mock_session.post.return_value = mock_response

        client = OllamaClient()
        client.generate("Test prompt", system_prompt="System context")

        # Verify the request included system prompt
        call_args = mock_session.post.call_args
        request_data = call_args[1]["json"]
        assert "system" in request_data
        assert request_data["system"] == "System context"

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_generate_json(self, mock_session):
        """Test JSON generation."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "response": '{"key": "value"}'
        }
        mock_session.post.return_value = mock_response

        client = OllamaClient()
        response = client.generate_json("Test prompt")

        assert response == {"key": "value"}

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_generate_json_with_extraneous_text(self, mock_session):
        """Test JSON generation when response contains extra text."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "response": "Here is the JSON: {'key': 'value'}\nEnd"
        }
        mock_session.post.return_value = mock_response

        client = OllamaClient()
        response = client.generate_json("Test prompt")

        # Should extract JSON from response
        assert response == {"key": "value"}

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_chat(self, mock_session):
        """Test chat completion."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "message": {"content": "Chat response"}
        }
        mock_session.post.return_value = mock_response

        client = OllamaClient()
        messages = [
            {"role": "user", "content": "Hello"}
        ]
        response = client.chat(messages)

        assert response == "Chat response"


@pytest.mark.unit
class TestTranscriptProcessor:
    """Tests for transcript processor."""

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_init(self, mock_session):
        """Test processor initialization."""
        processor = TranscriptProcessor()
        assert processor.client is not None

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_init_with_custom_client(self, mock_session):
        """Test processor with custom client."""
        mock_client = MagicMock()
        processor = TranscriptProcessor(client=mock_client)
        assert processor.client == mock_client

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_prepare_transcript_text(self, mock_session, mock_transcript):
        """Test transcript text preparation."""
        processor = TranscriptProcessor()
        text = processor._prepare_transcript_text(mock_transcript)

        assert "[00:00:00] Hello world" in text
        assert "[00:00:02] This is a test" in text
        assert "[00:00:04] End of test" in text

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_prepare_transcript_text_with_max_length(self, mock_session, mock_transcript):
        """Test transcript text preparation with max length limit."""
        processor = TranscriptProcessor()
        # Set very small max length
        text = processor._prepare_transcript_text(mock_transcript, max_length=30)

        # Should only include first segment or less
        lines = text.split("\n")
        assert len(lines) <= 2

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_format_timestamp(self, mock_session):
        """Test timestamp formatting."""
        processor = TranscriptProcessor()

        assert processor._format_timestamp(0) == "00:00:00"
        assert processor._format_timestamp(3661.5) == "01:01:01"
        assert processor._format_timestamp(65) == "00:01:05"

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_parse_text_response_summary(self, mock_session, mock_ollama_response):
        """Test parsing AI response for summary."""
        processor = TranscriptProcessor()
        response = processor._parse_text_response(mock_ollama_response)

        assert "summary" in response
        assert "key_points" in response
        assert "main_topics" in response
        assert "vocabulary" in response
        assert "action_items" in response
        assert "related_topics" in response

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_parse_text_response_key_points(self, mock_session, mock_ollama_response):
        """Test parsing key points from AI response."""
        processor = TranscriptProcessor()
        response = processor._parse_text_response(mock_ollama_response)

        assert len(response["key_points"]) == 3
        assert "Ollama" in response["key_points"][0]
        assert "多种输出格式" in response["key_points"][1]

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_parse_vocabulary_text(self, mock_session):
        """Test vocabulary text parsing."""
        processor = TranscriptProcessor()
        vocab_text = """
1. API: Application Programming Interface
2. JSON: JavaScript Object Notation，一种轻量级的数据交换格式
"""

        vocab = processor._parse_vocabulary_text(vocab_text)

        assert len(vocab) == 2
        assert vocab[0]["term"] == "API"
        assert "Application Programming Interface" in vocab[0]["definition"]
        assert vocab[1]["term"] == "JSON"

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_parse_vocabulary_with_markdown(self, mock_session):
        """Test parsing vocabulary with markdown formatting."""
        processor = TranscriptProcessor()
        vocab_text = """
**API**: Application Programming Interface
**JSON**: JavaScript Object Notation
"""

        vocab = processor._parse_vocabulary_text(vocab_text)

        assert len(vocab) == 2
        assert vocab[0]["term"] == "API"
        assert vocab[1]["term"] == "JSON"

    @patch('src.processors.ollama_client.OllamaClient._session')
    def test_parse_vocabulary_with_brackets(self, mock_session):
        """Test parsing vocabulary with bracket notation."""
        processor = TranscriptProcessor()
        vocab_text = """
【API】Application Programming Interface
【JSON】JavaScript Object Notation
"""

        vocab = processor._parse_vocabulary_text(vocab_text)

        assert len(vocab) == 2
        assert vocab[0]["term"] == "API"
        assert vocab[1]["term"] == "JSON"
