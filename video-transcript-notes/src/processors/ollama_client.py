"""Ollama client for local AI processing."""

import json
import re
from functools import lru_cache
from typing import List, Optional
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

import requests
from requests.exceptions import RequestException

from ..utils.config import settings
from ..utils import logger
from ..extractors.base import Transcript


class OllamaClient:
    """Client for interacting with Ollama API with connection pooling."""

    # Class-level session for connection pooling
    _session = None

    def __init__(
        self,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        timeout: Optional[int] = None,
    ):
        """Initialize Ollama client.

        Args:
            base_url: Ollama API base URL
            model: Model name to use
            timeout: Request timeout in seconds
        """
        self.base_url = (base_url or settings.ollama_base_url).rstrip("/")
        self.model = model or settings.ollama_model
        self.timeout = timeout or settings.ollama_timeout

        # Initialize session with connection pooling and retry logic
        if OllamaClient._session is None:
            OllamaClient._session = self._create_session()

    @classmethod
    def _create_session(cls) -> requests.Session:
        """Create a session with connection pooling and retry logic."""
        session = requests.Session()

        # Configure retry strategy
        retry_strategy = Retry(
            total=3,  # Total number of retries
            backoff_factor=0.5,  # Wait 0.5, 1, 2 seconds between retries
            status_forcelist=[429, 500, 502, 503, 504],  # Retry on these status codes
            allowed_methods=["POST", "GET"],  # Retry for these methods
        )

        # Mount adapter with retry strategy
        adapter = HTTPAdapter(
            max_retries=retry_strategy,
            pool_connections=10,  # Number of connection pools to cache
            pool_maxsize=10,  # Maximum number of connections in pool
        )
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        return session

    def _make_request(self, endpoint: str, data: dict) -> dict:
        """Make request to Ollama API.

        Args:
            endpoint: API endpoint
            data: Request data

        Returns:
            Response data

        Raises:
            RequestException: If request fails
        """
        url = f"{self.base_url}/api/{endpoint}"
        try:
            response = OllamaClient._session.post(url, json=data, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except RequestException as e:
            logger.error(f"Ollama API request failed: {e}")
            raise RequestException(f"Ollama API request failed: {e}")

    def check_connection(self) -> bool:
        """Check if Ollama is running and accessible.

        Returns:
            True if connection successful
        """
        try:
            response = OllamaClient._session.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except RequestException:
            return False

    @lru_cache(maxsize=1)
    def list_models(self) -> List[str]:
        """List available models with caching.

        Returns:
            List of model names
        """
        try:
            response = OllamaClient._session.get(f"{self.base_url}/api/tags", timeout=5)
            response.raise_for_status()
            data = response.json()
            return [model["name"] for model in data.get("models", [])]
        except RequestException:
            return []

    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        format: Optional[str] = None,  # "json" for JSON output
    ) -> str:
        """Generate text using Ollama.

        Args:
            prompt: User prompt
            system_prompt: System prompt for context
            temperature: Sampling temperature (0-1)
            format: Output format ("json" for structured output)

        Returns:
            Generated text
        """
        data = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_ctx": 4096,  # Context window size
            },
        }

        if system_prompt:
            data["system"] = system_prompt

        if format:
            data["format"] = format

        response = self._make_request("generate", data)
        return response.get("response", "")

    def generate_json(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
    ) -> dict:
        """Generate JSON output using Ollama.

        Args:
            prompt: User prompt
            system_prompt: System prompt
            temperature: Sampling temperature

        Returns:
            Parsed JSON response
        """
        response = self.generate(prompt, system_prompt, temperature, format="json")

        try:
            return json.loads(response)
        except json.JSONDecodeError as e:
            # Try to extract JSON from response
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(response[start:end])
            raise ValueError(f"Failed to parse JSON response: {e}")

    def chat(
        self,
        messages: List[dict],
        temperature: float = 0.7,
        format: Optional[str] = None,
    ) -> str:
        """Chat with Ollama using conversation history.

        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            format: Output format

        Returns:
            Generated response
        """
        data = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
            },
        }

        if format:
            data["format"] = format

        response = self._make_request("chat", data)
        return response.get("message", {}).get("content", "")


class TranscriptProcessor:
    """Process transcripts using Ollama for note generation."""

    # System prompts for different tasks
    SYSTEM_PROMPT_SUMMARY = """你是一位专业的学习笔记创建专家，擅长从视频转录文本中提炼核心知识。
你的任务是分析视频转录内容，生成全面、结构化的中文学习笔记。
请用简体中文回答，内容要详细、具体，便于学习和复习。
笔记应该包含：视频概述、核心知识点、关键概念解释、实践建议等。"""

    SYSTEM_PROMPT_KEY_POINTS = """你是一位专业的内容分析师，擅长从教育内容中提取关键信息。
请仔细阅读转录文本，识别并提取最重要的要点、见解和收获。
用简体中文列出，每条要点要具体、完整。"""

    SYSTEM_PROMPT_VOCABULARY = """你是一位专业术语解释专家，擅长识别和解释技术术语与概念。
请从视频内容中提取重要的专业术语、概念，并提供清晰、详细的中文解释。
解释要包含定义、背景、应用场景等。"""

    def __init__(self, client: Optional[OllamaClient] = None):
        """Initialize transcript processor.

        Args:
            client: Ollama client instance
        """
        self.client = client or OllamaClient()

    def _prepare_transcript_text(
        self, transcript: Transcript, max_length: int = 16000
    ) -> str:
        """Prepare transcript text for processing with optimized joining.

        Args:
            transcript: Transcript object
            max_length: Maximum character length (increased for better context)

        Returns:
            Formatted transcript text
        """
        # Pre-allocate list for better performance
        segments_text = []
        current_length = 0
        timestamp_format = self._format_timestamp

        # Use list comprehension for better performance with large transcripts
        for segment in transcript.segments:
            # Format timestamp inline to avoid function call overhead
            hours = int(segment.start_time // 3600)
            minutes = int((segment.start_time % 3600) // 60)
            secs = int(segment.start_time % 60)
            timestamp = f"{hours:02d}:{minutes:02d}:{secs:02d}"

            segment_text = f"[{timestamp}] {segment.text}"

            # Check length before adding
            new_length = current_length + len(segment_text) + 1  # +1 for newline
            if new_length > max_length:
                break

            segments_text.append(segment_text)
            current_length = new_length

        # Single join operation instead of repeated concatenation
        return "\n".join(segments_text)

    def _format_timestamp(self, seconds: float) -> str:
        """Format timestamp in HH:MM:SS format."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

    def generate_summary(self, transcript: Transcript) -> dict:
        """Generate summary and structured notes from transcript.

        Args:
            transcript: Video transcript

        Returns:
            Dictionary with structured notes
        """
        transcript_text = self._prepare_transcript_text(transcript)

        prompt = f"""请详细分析以下视频转录内容，生成结构化的中文学习笔记。

视频标题：{transcript.video_info.title}
视频作者：{transcript.video_info.author}
视频时长：{transcript.video_info.duration}秒

视频转录内容：
{transcript_text}

请按照以下格式返回学习笔记，所有内容必须使用简体中文：

【内容概述】
请写3-5段的详细内容概述，包括：
1. 视频主题和背景介绍
2. 核心内容和讲解重点
3. 主要结论和价值
每段至少100字，要全面具体。

【关键要点】
请列出5个最重要的关键要点，每个要点要详细、具体、完整。

【主要主题】
请列出3个主要讨论的主题。

【专业术语】
请列出3-5个重要的专业术语或概念，并提供详细的中文解释（每条不少于50字）。

【行动建议】
请提供3个具体的、可操作的行动建议。

【相关主题】
请列出2-3个相关的延伸学习主题。

要求：
1. 所有内容用简体中文
2. 每个要点要具体、详细，不要泛泛而谈
3. 术语解释要包含定义、背景、应用等
4. 行动建议要具有可操作性
5. 内容越多越好，越详细越好

请严格按照上述格式输出，方便解析。"""

        response = self.client.generate(
            prompt=prompt,
            system_prompt=self.SYSTEM_PROMPT_SUMMARY,
            temperature=0.5,
        )

        # Parse the response
        return self._parse_text_response(response)

    def _parse_text_response(self, response: str) -> dict:
        """Parse text response into structured format.

        Args:
            response: Raw text response from AI

        Returns:
            Parsed structured data
        """
        import re

        result = {
            "summary": "",
            "key_points": [],
            "main_topics": [],
            "vocabulary": [],
            "action_items": [],
            "related_topics": []
        }

        # Try to parse the response
        current_section = None
        current_content = []

        lines = response.split('\n')
        for line in lines:
            line = line.strip()

            # Detect section headers
            if line.startswith('【内容概述】') or line.startswith('# 内容概述') or line.startswith('## 内容概述'):
                if current_section == 'summary' and current_content:
                    result['summary'] = '\n'.join(current_content).strip()
                current_section = 'summary'
                current_content = []
                continue

            elif line.startswith('【关键要点】') or line.startswith('# 关键要点') or line.startswith('## 关键要点'):
                if current_section == 'summary' and current_content:
                    result['summary'] = '\n'.join(current_content).strip()
                current_section = 'key_points'
                current_content = []
                continue

            elif line.startswith('【主要主题】') or line.startswith('# 主要主题') or line.startswith('## 主要主题'):
                if current_section == 'key_points' and current_content:
                    for item in current_content:
                        if item.strip():
                            result['key_points'].append(item.strip())
                current_section = 'main_topics'
                current_content = []
                continue

            elif line.startswith('【专业术语】') or line.startswith('# 专业术语') or line.startswith('## 专业术语'):
                if current_section == 'main_topics' and current_content:
                    for item in current_content:
                        if item.strip():
                            result['main_topics'].append(item.strip())
                current_section = 'vocabulary'
                current_content = []
                continue

            elif line.startswith('【行动建议】') or line.startswith('# 行动建议') or line.startswith('## 行动建议'):
                if current_section == 'vocabulary' and current_content:
                    # Parse vocabulary items
                    vocab_text = '\n'.join(current_content)
                    result['vocabulary'] = self._parse_vocabulary_text(vocab_text)
                current_section = 'action_items'
                current_content = []
                continue

            elif line.startswith('【相关主题】') or line.startswith('# 相关主题') or line.startswith('## 相关主题'):
                if current_section == 'action_items' and current_content:
                    for item in current_content:
                        if item.strip():
                            result['action_items'].append(item.strip())
                current_section = 'related_topics'
                current_content = []
                continue

            # Add content to current section
            if current_section:
                current_content.append(line)

        # Handle last section
        if current_section == 'summary' and current_content:
            result['summary'] = '\n'.join(current_content).strip()
        elif current_section == 'key_points' and current_content:
            for item in current_content:
                if item.strip():
                    result['key_points'].append(item.strip())
        elif current_section == 'main_topics' and current_content:
            for item in current_content:
                if item.strip():
                    result['main_topics'].append(item.strip())
        elif current_section == 'vocabulary' and current_content:
            vocab_text = '\n'.join(current_content)
            result['vocabulary'] = self._parse_vocabulary_text(vocab_text)
        elif current_section == 'action_items' and current_content:
            for item in current_content:
                if item.strip():
                    result['action_items'].append(item.strip())
        elif current_section == 'related_topics' and current_content:
            for item in current_content:
                if item.strip():
                    result['related_topics'].append(item.strip())

        return result

    def _parse_vocabulary_text(self, text: str) -> list:
        """Parse vocabulary text into list of term-definition pairs.

        Args:
            text: Raw vocabulary text

        Returns:
            List of dict with 'term' and 'definition'
        """
        vocab_items = []

        # Try different patterns
        lines = text.split('\n')
        current_term = None
        current_def = []

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Check if line starts with a term pattern (e.g., "1. 术语:", "**术语**:", "术语：")
            term_patterns = [
                r'^\d+\.?\s*[:：]\s*(.+)$',
                r'^[\*\*]?(.+?)[:：]\*\*?\s*(.+)$',
                r'^【(.+?)】',
                r'^(.+?)[:：](.+)$',
            ]

            matched = False
            for pattern in term_patterns:
                match = re.match(pattern, line)
                if match:
                    # Save previous item if exists
                    if current_term and current_def:
                        vocab_items.append({
                            'term': current_term,
                            'definition': ' '.join(current_def).strip()
                        })

                    # Start new item
                    groups = match.groups()
                    if len(groups) == 2:
                        current_term = groups[0].strip()
                        current_def = [groups[1].strip()]
                    else:
                        current_term = groups[0].strip()
                        current_def = []
                    matched = True
                    break

            if not matched and current_term:
                # Add to current definition
                current_def.append(line)

        # Don't forget last item
        if current_term and current_def:
            vocab_items.append({
                'term': current_term,
                'definition': ' '.join(current_def).strip()
            })

        return vocab_items

    def extract_key_points(self, transcript: Transcript, count: int = 10) -> List[str]:
        """Extract key points from transcript.

        Args:
            transcript: Video transcript
            count: Number of key points to extract

        Returns:
            List of key points
        """
        transcript_text = self._prepare_transcript_text(transcript)

        prompt = f"""请从以下视频转录内容中提取{count}个最重要的关键要点：

视频标题：{transcript.video_info.title}

转录内容：
{transcript_text}

请用简体中文提供{count}个关键要点的详细列表，每个要点要具体完整。"""

        response = self.client.generate(
            prompt=prompt,
            system_prompt=self.SYSTEM_PROMPT_KEY_POINTS,
            temperature=0.5,
        )

        # Parse numbered list
        points = []
        for line in response.split("\n"):
            line = line.strip()
            if not line:
                continue
            # Remove numbering
            for prefix in [f"{i}." for i in range(1, count + 1)] + ["-", "*"]:
                if line.startswith(prefix):
                    points.append(line[len(prefix):].strip())
                    break

        return points[:count]

    def extract_vocabulary(self, transcript: Transcript) -> List[dict]:
        """Extract key vocabulary and concepts.

        Args:
            transcript: Video transcript

        Returns:
            List of vocabulary items with definitions
        """
        transcript_text = self._prepare_transcript_text(transcript)

        prompt = f"""请从以下视频转录内容中提取专业术语、概念和关键词汇：

视频标题：{transcript.video_info.title}

转录内容：
{transcript_text}

请使用以下JSON格式返回：
{{
    "vocabulary": [
        {{"term": "术语", "definition": "详细的中文解释，包含定义、背景、应用场景等"}},
        ...
    ]
}}

用简体中文回答，术语解释要详细具体，每条不少于50字。"""

        response = self.client.generate_json(
            prompt=prompt,
            system_prompt=self.SYSTEM_PROMPT_VOCABULARY,
            temperature=0.5,
        )

        return response.get("vocabulary", [])
