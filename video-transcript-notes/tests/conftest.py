"""Pytest configuration and shared fixtures."""

import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import MagicMock

import pytest

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test outputs."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def mock_video_info():
    """Mock video info data."""
    from src.extractors.base import VideoInfo
    return VideoInfo(
        title="Test Video Title",
        description="Test video description",
        author="Test Author",
        duration=600,
        upload_date="2024-01-15",
        url="https://www.youtube.com/watch?v=test123",
        thumbnail_url="https://i.ytimg.com/vi/test123/maxresdefault.jpg"
    )


@pytest.fixture
def mock_transcript(mock_video_info):
    """Mock transcript data."""
    from src.extractors.base import Transcript, TranscriptSegment
    return Transcript(
        video_info=mock_video_info,
        language="en",
        is_auto_generated=False,
        segments=[
            TranscriptSegment(text="Hello world", start_time=0.0, end_time=2.0),
            TranscriptSegment(text="This is a test", start_time=2.0, end_time=4.0),
            TranscriptSegment(text="End of test", start_time=4.0, end_time=6.0),
        ]
    )


@pytest.fixture
def mock_ollama_response():
    """Mock Ollama API response."""
    return """【内容概述】
这是一个测试视频，介绍了如何使用AI工具生成学习笔记。
视频涵盖了从视频提取到AI处理的完整流程。

【关键要点】
1. 使用Ollama进行本地AI处理
2. 支持多种输出格式
3. 界面完全中文化

【主要主题】
AI工具，学习笔记，视频处理

【专业术语】
Ollama: 本地AI运行工具
转录: 将视频转换为文本

【行动建议】
1. 安装Ollama
2. 下载Python依赖
3. 运行第一个视频

【相关主题】
AI学习，笔记系统"""


@pytest.fixture
def mock_settings(monkeypatch, temp_dir):
    """Mock settings with temp directory."""
    import src.utils.config as config_module

    mock_settings = MagicMock()
    mock_settings.ollama_base_url = "http://localhost:11434"
    mock_settings.ollama_model = "qwen3:8b"
    mock_settings.ollama_timeout = 120
    mock_settings.output_dir = temp_dir / "notes"
    mock_settings.log_level = "INFO"
    mock_settings.log_dir = temp_dir / "logs"
    mock_settings.ensure_output_dir.return_value = mock_settings.output_dir

    # Create the output directory
    mock_settings.output_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(config_module, "settings", mock_settings)
    return mock_settings


@pytest.fixture
def mock_ollama_client(monkeypatch):
    """Mock Ollama client."""
    from src.processors.ollama_client import OllamaClient

    mock_client = MagicMock(spec=OllamaClient)
    mock_client.check_connection.return_value = True
    mock_client.list_models.return_value = ["qwen3:8b", "llama3.2", "phi3"]
    mock_client.generate.return_value = "Mocked AI response"
    mock_client.generate_json.return_value = {"vocabulary": []}

    return mock_client
