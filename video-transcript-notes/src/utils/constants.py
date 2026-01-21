"""Application constants.

This module contains constants used throughout the application to avoid
magic numbers and strings in the code.
"""

from enum import Enum


class ExportFormat(str, Enum):
    """Supported export formats."""
    OBSIDIAN = "obsidian"
    NOTION = "notion"
    JSON = "json"


class ProgressStep(str, Enum):
    """Progress step messages for GUI."""
    EXTRACTING_INFO = "正在提取视频信息..."
    FETCHING_SUBTITLES = "正在获取字幕内容..."
    AI_PROCESSING = "正在使用AI生成学习笔记..."
    CREATING_FILE = "正在创建笔记文件..."
    COMPLETE = "处理完成！"


# Ollama configuration
DEFAULT_OLLAMA_URL = "http://localhost:11434"
DEFAULT_OLLAMA_MODEL = "qwen3:8b"
DEFAULT_OLLAMA_TIMEOUT = 120  # seconds
OLLAMA_CONTEXT_WINDOW = 4096  # tokens
DEFAULT_TEMPERATURE = 0.7

# Transcript processing
DEFAULT_TRANSCRIPT_MAX_LENGTH = 16000  # characters
DEFAULT_SEGMENT_LENGTH = 4000  # characters
DEFAULT_OVERLAP_SIZE = 200  # characters

# Cache sizes
MODEL_LIST_CACHE_SIZE = 1
YOUTUBE_INFO_CACHE_SIZE = 32
CONNECTION_POOL_SIZE = 10
MAX_RETRIES = 3
RETRY_BACKOFF_FACTOR = 0.5

# Retry status codes
RETRY_STATUS_CODES = [429, 500, 502, 503, 504]

# Supported subtitle languages (default preference)
DEFAULT_LANGUAGES = ["en", "zh-Hans", "zh-Hant"]

# Output formats
OUTPUT_FORMATS = [ExportFormat.OBSIDIAN.value, ExportFormat.NOTION.value, ExportFormat.JSON.value]

# File size limits
MAX_FILENAME_LENGTH = 100
MAX_TRANSCRIPT_LENGTH = 16000

# Logging
DEFAULT_LOG_LEVEL = "INFO"
LOG_FILE_NAME = "video-notes.log"

# URL patterns
YOUTUBE_URL_PATTERN = r"^(https?://)?(www\.)?(youtube\.com|youtu\.be)/"
BILIBILI_URL_PATTERN = r"^(https?://)?(www\.)?bilibili\.com/"
VIMEO_URL_PATTERN = r"^(https?://)?(www\.)?vimeo\.com/"
TED_URL_PATTERN = r"^(https?://)?(www\.)?ted\.com/talks/"

# Filename sanitization
INVALID_FILENAME_CHARS = '<>:"/\\|?*'
