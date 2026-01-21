"""Base video extractor interface."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class TranscriptSegment:
    """A segment of transcript with timing information."""

    text: str
    start_time: float
    end_time: float


@dataclass
class VideoInfo:
    """Information about a video."""

    title: str
    description: str
    author: str
    duration: int  # in seconds
    upload_date: str
    url: str
    thumbnail_url: Optional[str] = None


@dataclass
class Transcript:
    """Complete transcript with video metadata."""

    video_info: VideoInfo
    segments: List[TranscriptSegment]
    language: str
    is_auto_generated: bool = False


class BaseExtractor(ABC):
    """Base class for video transcript extractors."""

    @abstractmethod
    def can_handle(self, url: str) -> bool:
        """Check if this extractor can handle the given URL."""
        pass

    @abstractmethod
    async def extract(self, url: str) -> Transcript:
        """Extract transcript from video URL."""
        pass

    @abstractmethod
    def get_video_info(self, url: str) -> VideoInfo:
        """Get video information without transcript."""
        pass
