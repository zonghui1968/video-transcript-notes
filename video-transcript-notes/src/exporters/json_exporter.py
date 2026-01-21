"""JSON exporter for video transcripts and notes."""

import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from ..extractors.base import Transcript
from ..utils import logger


class JSONExporter:
    """Export transcript and notes to JSON format."""

    def export(
        self,
        transcript: Transcript,
        notes_data: Optional[dict],
        output_file: Optional[str] = None
    ) -> Path:
        """Export transcript and notes to JSON file.

        Args:
            transcript: Video transcript
            notes_data: Optional processed notes data
            output_file: Optional custom filename

        Returns:
            Path to exported JSON file
        """
        from ..utils.config import settings

        # Generate filename
        if output_file:
            filename = output_file if output_file.endswith('.json') else f"{output_file}.json"
        else:
            safe_title = self._sanitize_filename(transcript.video_info.title)
            filename = f"{safe_title}_{transcript.video_info.upload_date or 'unknown'}.json"

        output_path = settings.ensure_output_dir() / filename

        # Prepare data
        data = {
            "video_info": {
                "title": transcript.video_info.title,
                "description": transcript.video_info.description,
                "author": transcript.video_info.author,
                "duration": transcript.video_info.duration,
                "duration_formatted": self._format_duration(transcript.video_info.duration),
                "upload_date": transcript.video_info.upload_date,
                "url": transcript.video_info.url,
                "thumbnail_url": transcript.video_info.thumbnail_url,
            },
            "transcript": {
                "language": transcript.language,
                "is_auto_generated": transcript.is_auto_generated,
                "segment_count": len(transcript.segments),
                "segments": [
                    {
                        "text": seg.text,
                        "start_time": seg.start_time,
                        "end_time": seg.end_time,
                        "timestamp": self._format_timestamp(seg.start_time),
                    }
                    for seg in transcript.segments
                ],
            },
            "generated_at": datetime.now().isoformat(),
        }

        # Add notes if available
        if notes_data:
            data["notes"] = notes_data

        # Write JSON file
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"JSON export created: {output_path}")
        except Exception as e:
            logger.error(f"Failed to create JSON file: {e}")
            raise

        return output_path

    def _sanitize_filename(self, title: str) -> str:
        """Sanitize title for use as filename."""
        # Remove invalid characters
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            title = title.replace(char, '_')
        # Limit length
        return title[:100]

    def _format_duration(self, seconds: int) -> str:
        """Format duration in human-readable format."""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60

        if hours > 0:
            return f"{hours}h {minutes}m {secs}s"
        elif minutes > 0:
            return f"{minutes}m {secs}s"
        else:
            return f"{secs}s"

    def _format_timestamp(self, seconds: float) -> str:
        """Format timestamp in HH:MM:SS format."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
