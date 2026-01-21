"""Tests for utility modules."""

import pytest
from pathlib import Path

from src.utils.messages import get_error, get_success, ERROR_MESSAGES, SUCCESS_MESSAGES
from src.utils.exceptions import (
    VideoTranscriptError,
    UnsupportedURLError,
    TranscriptExtractionError,
    NoSubtitlesError,
    OllamaConnectionError,
    OllamaModelError,
    AIProcessingError,
    FileCreationError,
    NotionAPIError,
    NetworkError,
)


class TestMessages:
    """Tests for message system."""

    def test_get_error_existing_key(self):
        """Test getting error message for existing key."""
        error = get_error("ollama_not_running")
        assert "Ollama 未运行" in error
        assert "ollama serve" in error

    def test_get_error_with_params(self):
        """Test getting error message with parameters."""
        error = get_error("unsupported_url", url="https://example.com")
        assert "不支持的视频 URL" in error

    def test_get_error_nonexistent_key(self):
        """Test getting error message for nonexistent key."""
        error = get_error("nonexistent_key")
        assert "错误：nonexistent_key" in error

    def test_get_success_existing_key(self):
        """Test getting success message for existing key."""
        success = get_success("ai_processing_complete")
        assert "AI 处理完成" in success

    def test_get_success_with_params(self):
        """Test getting success message with parameters."""
        success = get_success("transcript_extracted", count=100)
        assert "100" in success

    def test_get_success_nonexistent_key(self):
        """Test getting success message for nonexistent key."""
        success = get_success("nonexistent_key")
        assert "成功：nonexistent_key" in success


class TestExceptions:
    """Tests for custom exceptions."""

    def test_video_transcript_error_base(self):
        """Test base VideoTranscriptError."""
        error = VideoTranscriptError("test_key", param1="value1")
        assert error.message_key == "test_key"
        assert error.params == {"param1": "value1"}
        assert str(error) == "test_key"

    def test_unsupported_url_error(self):
        """Test UnsupportedURLError."""
        error = UnsupportedURLError(url="https://invalid.com")
        assert isinstance(error, VideoTranscriptError)
        assert error.message_key == "unsupported_url"
        assert error.params.get("url") == "https://invalid.com"

    def test_transcript_extraction_error(self):
        """Test TranscriptExtractionError."""
        error = TranscriptExtractionError(error="Network timeout")
        assert error.message_key == "transcript_extraction_failed"
        assert error.params.get("error") == "Network timeout"

    def test_no_subtitles_error(self):
        """Test NoSubtitlesError."""
        error = NoSubtitlesError()
        assert isinstance(error, VideoTranscriptError)

    def test_ollama_connection_error(self):
        """Test OllamaConnectionError."""
        error = OllamaConnectionError()
        assert isinstance(error, VideoTranscriptError)

    def test_ollama_model_error(self):
        """Test OllamaModelError."""
        error = OllamaModelError(model="invalid_model")
        assert error.message_key == "ollama_model_failed"
        assert error.params.get("model") == "invalid_model"

    def test_ai_processing_error(self):
        """Test AIProcessingError."""
        error = AIProcessingError(error="Processing failed")
        assert error.message_key == "ai_processing_failed"
        assert error.params.get("error") == "Processing failed"

    def test_file_creation_error(self):
        """Test FileCreationError."""
        error = FileCreationError(path="/invalid/path/file.md")
        assert error.message_key == "file_creation_failed"
        assert error.params.get("path") == "/invalid/path/file.md"

    def test_notion_api_error(self):
        """Test NotionAPIError."""
        error = NotionAPIError(error="API request failed")
        assert error.message_key == "notion_api_failed"
        assert error.params.get("error") == "API request failed"

    def test_network_error(self):
        """Test NetworkError."""
        error = NetworkError(error="Connection timeout")
        assert error.message_key == "network_error"
        assert error.params.get("error") == "Connection timeout"


class TestLoggingConfig:
    """Tests for logging configuration."""

    def test_logger_creation(self, temp_dir):
        """Test that logger can be created."""
        from src.utils.logging_config import setup_logging

        logger = setup_logging("test_logger")
        assert logger.name == "test_logger"
        assert logger is not None

    def test_default_logger(self):
        """Test that default logger is available."""
        from src.utils.logging_config import logger

        assert logger is not None
        assert logger.name == "video-notes"
