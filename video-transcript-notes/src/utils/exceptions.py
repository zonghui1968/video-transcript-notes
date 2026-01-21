"""Custom exceptions for video transcript notes."""


class VideoTranscriptError(Exception):
    """Base exception for video transcript errors."""

    def __init__(self, message_key: str, **kwargs):
        """Initialize exception with message key and parameters.

        Args:
            message_key: Key for error message in messages.py
            **kwargs: Parameters for message formatting
        """
        self.message_key = message_key
        self.params = kwargs
        super().__init__(message_key)


class UnsupportedURLError(VideoTranscriptError):
    """Raised when URL is not supported by any extractor."""

    pass


class TranscriptExtractionError(VideoTranscriptError):
    """Raised when transcript extraction fails."""

    pass


class NoSubtitlesError(VideoTranscriptError):
    """Raised when video has no available subtitles."""

    pass


class OllamaConnectionError(VideoTranscriptError):
    """Raised when cannot connect to Ollama."""

    pass


class OllamaModelError(VideoTranscriptError):
    """Raised when Ollama model is not found or fails."""

    pass


class AIProcessingError(VideoTranscriptError):
    """Raised when AI processing fails."""

    pass


class FileCreationError(VideoTranscriptError):
    """Raised when file creation fails."""

    pass


class NotionAPIError(VideoTranscriptError):
    """Raised when Notion API operation fails."""

    pass


class NetworkError(VideoTranscriptError):
    """Raised when network operation fails."""

    pass
