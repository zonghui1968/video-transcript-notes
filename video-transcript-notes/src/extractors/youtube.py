"""YouTube transcript extractor using youtube-transcript-api."""

import asyncio
import re
from functools import lru_cache
from typing import List, Optional

import yt_dlp
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
)

from .base import BaseExtractor, Transcript, TranscriptSegment, VideoInfo


class YouTubeExtractor(BaseExtractor):
    """Extract transcripts from YouTube videos with caching."""

    YOUTUBE_URL_PATTERN = re.compile(
        r"https?://(www\.)?(youtube\.com|youtu\.be)/.+"
    )

    def __init__(self, languages: Optional[List[str]] = None):
        """Initialize YouTube extractor.

        Args:
            languages: List of language codes to prefer (e.g., ['en', 'zh-Hans'])
        """
        self.languages = languages or ["en", "zh-Hans", "zh-Hant"]

    def can_handle(self, url: str) -> bool:
        """Check if URL is a YouTube URL."""
        return bool(self.YOUTUBE_URL_PATTERN.match(url))

    def _extract_video_id(self, url: str) -> str:
        """Extract video ID from YouTube URL."""
        # Handle various YouTube URL formats
        patterns = [
            r"youtube\.com/watch\?v=([^&]+)",
            r"youtu\.be/([^?]+)",
            r"youtube\.com/embed/([^?]+)",
            r"youtube\.com/v/([^?]+)",
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)

        raise ValueError(f"Could not extract video ID from URL: {url}")

    async def extract(self, url: str) -> Transcript:
        """Extract transcript from YouTube video.

        Args:
            url: YouTube video URL

        Returns:
            Transcript object with video info and transcript segments
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._extract_sync, url)

    def _extract_sync(self, url: str) -> Transcript:
        """Synchronous extraction implementation."""
        # Get video info using yt-dlp
        video_info = self._get_video_info(url)
        video_id = self._extract_video_id(url)

        # Try to get transcript using youtube-transcript-api
        segments = []
        is_auto = False
        language = "unknown"

        try:
            # Try manual subtitles first
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)

            # Try to find transcript in preferred languages
            transcript = None
            for lang in self.languages:
                try:
                    transcript = transcript_list.find_transcript([lang])
                    language = lang
                    break
                except NoTranscriptFound:
                    continue

            # If no manual transcript, try auto-generated
            if transcript is None:
                try:
                    transcript = transcript_list.find_manually_created_transcript()
                    language = transcript.language_code if hasattr(transcript, 'language_code') else self.languages[0]
                except NoTranscriptFound:
                    pass

            # Still no transcript? Try auto-generated
            if transcript is None:
                try:
                    transcript = transcript_list.find_generated_transcript()
                    is_auto = True
                    language = transcript.language_code if hasattr(transcript, 'language_code') else self.languages[0]
                except NoTranscriptFound:
                    pass

            if transcript is None:
                # Fall back to description
                segments = self._description_to_segments(video_info.description)
                if not segments:
                    raise ValueError(
                        "No subtitles found for this video. "
                        "The video may not have captions enabled."
                    )
            else:
                # Fetch and parse transcript
                transcript_data = transcript.fetch()
                segments = [
                    TranscriptSegment(
                        text=item["text"].strip(),
                        start_time=item["start"],
                        end_time=item["start"] + item.get("duration", 0),
                    )
                    for item in transcript_data
                    if item.get("text", "").strip()
                ]

        except (TranscriptsDisabled, NoTranscriptFound):
            # Fall back to description
            segments = self._description_to_segments(video_info.description)
            if not segments:
                raise ValueError(
                    "No subtitles found for this video. "
                    "The video may not have captions enabled."
                )
        except VideoUnavailable:
            raise ValueError(f"Video is unavailable: {url}")
        except Exception as e:
            # Try description as last resort
            segments = self._description_to_segments(video_info.description)
            if not segments:
                raise ValueError(f"Failed to extract transcript: {e}")

        return Transcript(
            video_info=video_info,
            segments=segments,
            language=language,
            is_auto_generated=is_auto,
        )

    def get_video_info(self, url: str) -> VideoInfo:
        """Get video information without transcript."""
        return self._get_video_info(url)

    @lru_cache(maxsize=32)
    def _get_video_info_raw(self, video_id: str) -> dict:
        """Get raw video info using yt-dlp with caching."""
        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "skip_download": True,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Use video_id instead of URL for better caching
                url = f"https://www.youtube.com/watch?v={video_id}"
                info = ydl.extract_info(url, download=False)
                return info
        except Exception as e:
            # Return minimal info if yt-dlp fails
            return {
                "title": "Unknown Title",
                "description": "",
                "uploader": "Unknown Author",
                "duration": 0,
                "upload_date": "",
                "thumbnail": None,
            }

    def _get_video_info(self, url: str) -> VideoInfo:
        """Get video information using yt-dlp."""
        video_id = self._extract_video_id(url)
        info = self._get_video_info_raw(video_id)

        return VideoInfo(
            title=info.get("title", "Unknown Title"),
            description=info.get("description", ""),
            author=info.get("uploader", "Unknown Author"),
            duration=info.get("duration", 0),
            upload_date=info.get("upload_date", ""),
            url=url,
            thumbnail_url=info.get("thumbnail"),
        )

    def _description_to_segments(self, description: str) -> List[TranscriptSegment]:
        """Convert video description to transcript segments (fallback)."""
        if not description:
            return []

        # Split by paragraphs and clean up
        paragraphs = []
        for p in description.split("\n"):
            p = p.strip()
            # Skip empty lines, timestamps, and common non-content lines
            if not p:
                continue
            if re.match(r"^[\d:]+$", p):
                continue
            if p.startswith(("http:", "https:", "www.")):
                continue
            if p.startswith(("Follow me", "Subscribe", "Social Media")):
                continue
            paragraphs.append(p)

        return [
            TranscriptSegment(text=p, start_time=0, end_time=0)
            for p in paragraphs
            if len(p) > 20  # Only substantial paragraphs
        ][:10]  # Limit to first 10 paragraphs
