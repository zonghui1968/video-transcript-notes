"""Configuration management for video transcript notes."""

from pathlib import Path
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from .constants import (
    DEFAULT_OLLAMA_URL,
    DEFAULT_OLLAMA_MODEL,
    DEFAULT_OLLAMA_TIMEOUT,
    DEFAULT_LOG_LEVEL,
    DEFAULT_SEGMENT_LENGTH,
    DEFAULT_OVERLAP_SIZE,
    OUTPUT_FORMATS,
    ExportFormat,
)


class Settings(BaseSettings):
    """Application settings.

    Settings are loaded from environment variables or .env file.
    Use pydantic-settings for type-safe configuration management.
    """

    # Ollama Configuration
    ollama_base_url: str = Field(default=DEFAULT_OLLAMA_URL, alias="OLLAMA_BASE_URL")
    ollama_model: str = Field(default=DEFAULT_OLLAMA_MODEL, alias="OLLAMA_MODEL")
    ollama_timeout: int = Field(default=DEFAULT_OLLAMA_TIMEOUT, alias="OLLAMA_TIMEOUT")

    # Notion Configuration
    notion_api_key: Optional[str] = Field(default=None, alias="NOTION_API_KEY")
    notion_database_id: Optional[str] = Field(default=None, alias="NOTION_DATABASE_ID")

    # Output Configuration
    output_dir: str = Field(default="./notes", alias="OUTPUT_DIR")
    default_format: str = Field(default="obsidian", alias="DEFAULT_FORMAT")

    # Transcript Processing
    max_segment_length: int = Field(default=DEFAULT_SEGMENT_LENGTH, alias="MAX_SEGMENT_LENGTH")
    overlap_size: int = Field(default=DEFAULT_OVERLAP_SIZE, alias="OVERLAP_SIZE")

    # Logging
    log_level: str = Field(default=DEFAULT_LOG_LEVEL, alias="LOG_LEVEL")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("default_format")
    @classmethod
    def validate_format(cls, v: str) -> str:
        """Validate that format is supported."""
        if v not in OUTPUT_FORMATS:
            raise ValueError(f"Invalid format: {v}. Must be one of {OUTPUT_FORMATS}")
        return v

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate that log level is valid."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"Invalid log level: {v}. Must be one of {valid_levels}")
        return v.upper()

    @property
    def output_path(self) -> Path:
        """Get output directory as absolute Path object."""
        return Path(self.output_dir).resolve()

    def ensure_output_dir(self) -> Path:
        """Ensure output directory exists and return absolute path.

        Returns:
            Path object pointing to the output directory
        """
        path = Path(self.output_dir).resolve()
        path.mkdir(parents=True, exist_ok=True)
        return path


# Global settings instance
settings = Settings()
