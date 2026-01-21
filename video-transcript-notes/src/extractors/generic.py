"""Generic video extractor using yt-dlp for multiple platforms."""

import asyncio
from typing import List, Optional

import yt_dlp

from .base import BaseExtractor, Transcript, TranscriptSegment, VideoInfo


class GenericExtractor(BaseExtractor):
    """Generic extractor for yt-dlp supported platforms."""

    # Supported platforms (subset of yt-dlp support list)
    SUPPORTED_PLATFORMS = [
        "bilibili.com",
        "vimeo.com",
        "ted.com",
        "twitch.tv",
        "dailymotion.com",
        "peertube",
        "archive.org",
    ]

    def __init__(self, languages: Optional[List[str]] = None):
        """Initialize generic extractor.

        Args:
            languages: List of language codes to prefer
        """
        self.languages = languages or ["en", "zh-Hans"]

    def can_handle(self, url: str) -> bool:
        """Check if this extractor can handle the URL."""
        for platform in self.SUPPORTED_PLATFORMS:
            if platform in url.lower():
                return True
        return False

    async def extract(self, url: str) -> Transcript:
        """Extract transcript from video."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._extract_sync, url)

    def _extract_sync(self, url: str) -> Transcript:
        """Synchronous extraction implementation."""
        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "writesubtitles": True,
            "writeautomaticsub": True,
            "subtitleslangs": self.languages,
            "skip_download": True,
            "subtitlesformat": "json3",
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

            # Get video info
            video_info = VideoInfo(
                title=info.get("title", "Unknown Title"),
                description=info.get("description", ""),
                author=info.get("uploader", info.get("channel", "Unknown Author")),
                duration=info.get("duration", 0),
                upload_date=info.get("upload_date", ""),
                url=url,
                thumbnail_url=info.get("thumbnail"),
            )

            # Extract transcript
            subtitles = self._get_subtitles(info, ydl)

            if not subtitles:
                # Try to get description as fallback transcript
                segments = self._description_to_segments(video_info.description)
                is_auto = False
                language = self.languages[0]
            else:
                segments = self._parse_subtitles(subtitles)
                is_auto = self._is_auto_generated(info)
                language = self._detect_language(info)

            return Transcript(
                video_info=video_info,
                segments=segments,
                language=language,
                is_auto_generated=is_auto,
            )

    def _get_subtitles(self, info: dict, ydl: yt_dlp.YoutubeDL) -> Optional[str]:
        """Get subtitles from video info."""
        # Try manual subtitles first
        if "subtitles" in info and info["subtitles"]:
            for lang in self.languages:
                if lang in info["subtitles"]:
                    sub_data = info["subtitles"][lang]
                    if isinstance(sub_data, list) and len(sub_data) > 0:
                        return ydl.urlopen(sub_data[0]["url"]).read().decode("utf-8")

        # Try automatic subtitles
        if "automatic_captions" in info and info["automatic_captions"]:
            for lang in self.languages:
                if lang in info["automatic_captions"]:
                    sub_data = info["automatic_captions"][lang]
                    if isinstance(sub_data, list) and len(sub_data) > 0:
                        return ydl.urlopen(sub_data[0]["url"]).read().decode("utf-8")

        return None

    def _parse_subtitles(self, subtitles_data: str) -> List[TranscriptSegment]:
        """Parse subtitle JSON data into segments."""
        import json

        try:
            data = json.loads(subtitles_data)
            segments = []

            for event in data.get("events", []):
                if "segs" not in event:
                    continue

                text_parts = []
                for seg in event["segs"]:
                    if "utf8" in seg:
                        text_parts.append(seg["utf8"])

                text = "".join(text_parts).strip()
                if not text:
                    continue

                segment = TranscriptSegment(
                    text=text,
                    start_time=event.get("tStartMs", 0) / 1000.0,
                    end_time=(event.get("tStartMs", 0) + event.get("dDurationMs", 0)) / 1000.0,
                )
                segments.append(segment)

            return segments

        except (json.JSONDecodeError, KeyError):
            # Fallback: treat as plain text
            return [
                TranscriptSegment(text=subtitles_data.strip(), start_time=0, end_time=0)
            ]

    def _description_to_segments(self, description: str) -> List[TranscriptSegment]:
        """Convert video description to transcript segments (fallback)."""
        if not description:
            return []

        # Split by paragraphs
        paragraphs = [p.strip() for p in description.split("\n\n") if p.strip()]

        return [
            TranscriptSegment(text=p, start_time=0, end_time=0) for p in paragraphs
        ]

    def _is_auto_generated(self, info: dict) -> bool:
        """Check if subtitles are auto-generated."""
        has_manual = bool(info.get("subtitles"))
        has_auto = bool(info.get("automatic_captions"))
        return has_auto and not has_manual

    def _detect_language(self, info: dict) -> str:
        """Detect the language of the transcript."""
        if info.get("subtitles"):
            return list(info["subtitles"].keys())[0]
        elif info.get("automatic_captions"):
            return list(info["automatic_captions"].keys())[0]
        return "unknown"

    def get_video_info(self, url: str) -> VideoInfo:
        """Get video information without transcript."""
        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "skip_download": True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

            return VideoInfo(
                title=info.get("title", "Unknown Title"),
                description=info.get("description", ""),
                author=info.get("uploader", info.get("channel", "Unknown Author")),
                duration=info.get("duration", 0),
                upload_date=info.get("upload_date", ""),
                url=url,
                thumbnail_url=info.get("thumbnail"),
            )
