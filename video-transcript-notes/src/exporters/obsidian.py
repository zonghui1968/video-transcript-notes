"""Obsidian Markdown note exporter."""

import re
from datetime import datetime
from pathlib import Path
from typing import Optional

import frontmatter

from ..extractors.base import Transcript
from ..utils.config import settings


class ObsidianExporter:
    """Export transcripts as Obsidian-compatible Markdown notes."""

    def __init__(self, output_dir: Optional[Path] = None):
        """Initialize Obsidian exporter.

        Args:
            output_dir: Output directory for notes
        """
        self.output_dir = output_dir or settings.ensure_output_dir()

    def _sanitize_filename(self, title: str) -> str:
        """Sanitize title for use as filename.

        Args:
            title: Original title

        Returns:
            Sanitized filename
        """
        # Remove invalid characters
        sanitized = re.sub(r'[<>:"/\\|?*]', "", title)
        # Replace multiple spaces with single space
        sanitized = re.sub(r"\s+", " ", sanitized)
        # Limit length
        return sanitized[:200].strip()

    def _format_timestamp(self, seconds: float) -> str:
        """Format timestamp in HH:MM:SS format."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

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

    def _create_frontmatter(
        self, transcript: Transcript, notes_data: Optional[dict] = None
    ) -> dict:
        """Create YAML frontmatter for Obsidian.

        Args:
            transcript: Video transcript
            notes_data: Processed notes data from AI

        Returns:
            Frontmatter dictionary
        """
        video_info = transcript.video_info

        frontmatter = {
            "type": "video-notes",
            "source": video_info.url,
            "title": video_info.title,
            "author": video_info.author,
            "duration": video_info.duration,
            "duration_formatted": self._format_duration(video_info.duration),
            "language": transcript.language,
            "created_at": datetime.now().isoformat(),
            "tags": self._extract_tags(video_info, transcript, notes_data),
        }

        # Add tags from notes if available
        if notes_data and notes_data.get("main_topics"):
            frontmatter["topics"] = notes_data["main_topics"]

        return frontmatter

    def _extract_tags(
        self, video_info, transcript: Transcript, notes_data: Optional[dict] = None
    ) -> list:
        """Extract tags for the note.

        Args:
            video_info: Video information
            transcript: Transcript object
            notes_data: Processed notes data

        Returns:
            List of tags
        """
        tags = ["video", "learning"]

        # Add language tag
        if transcript.language != "unknown":
            lang_map = {
                "en": "english",
                "zh-Hans": "chinese-simplified",
                "zh-Hant": "chinese-traditional",
                "ja": "japanese",
                "ko": "korean",
            }
            tags.append(lang_map.get(transcript.language, transcript.language))

        # Add domain-specific tags based on title/description
        text = f"{video_info.title} {video_info.description}".lower()

        domain_keywords = {
            "programming": ["code", "programming", "software", "development", "tutorial"],
            "science": ["science", "research", "physics", "chemistry", "biology"],
            "math": ["math", "mathematics", "statistics", "calculus"],
            "business": ["business", "entrepreneur", "startup", "marketing"],
            "design": ["design", "ux", "ui", "graphic"],
            "philosophy": ["philosophy", "ethics", "logic"],
        }

        for domain, keywords in domain_keywords.items():
            if any(keyword in text for keyword in keywords):
                tags.append(domain)
                break

        # Add topics from AI notes
        if notes_data and notes_data.get("main_topics"):
            for topic in notes_data["main_topics"][:3]:
                # Sanitize topic for tag format
                tag = topic.lower().replace(" ", "-").replace("/", "-")[:30]
                tags.append(tag)

        return list(set(tags))  # Remove duplicates

    def _create_note_content(
        self, transcript: Transcript, notes_data: Optional[dict] = None
    ) -> str:
        """Create markdown content for the note.

        Args:
            transcript: Video transcript
            notes_data: Processed notes data from AI

        Returns:
            Markdown content
        """
        video_info = transcript.video_info
        content_parts = []

        # Header
        content_parts.append(f"# {video_info.title}\n")

        # Video embed/info section
        content_parts.append("## 📺 Video Information\n")
        content_parts.append(f"- **Author**: {video_info.author}")
        content_parts.append(f"- **Duration**: {self._format_duration(video_info.duration)}")
        content_parts.append(f"- **Language**: {transcript.language}")
        content_parts.append(f"- **URL**: {video_info.url}")

        if video_info.description:
            # Truncate description
            desc = video_info.description[:500]
            if len(video_info.description) > 500:
                desc += "..."
            content_parts.append(f"\n**Description**:\n> {desc}\n")

        content_parts.append("---\n")

        # AI-generated content
        if notes_data:
            content_parts.append(self._format_ai_notes(notes_data))

        # Full transcript section
        content_parts.append("\n## 📝 Full Transcript\n")

        # Group segments into paragraphs for better readability
        current_paragraph = []
        last_end = 0

        for segment in transcript.segments:
            # If gap > 2 seconds, start new paragraph
            if segment.start_time - last_end > 2 and current_paragraph:
                content_parts.append(" ".join(current_paragraph) + "\n")
                current_paragraph = []

            current_paragraph.append(segment.text)
            last_end = segment.end_time

        if current_paragraph:
            content_parts.append(" ".join(current_paragraph) + "\n")

        return "\n".join(content_parts)

    def _format_ai_notes(self, notes_data: dict) -> str:
        """Format AI-generated notes into markdown.

        Args:
            notes_data: Processed notes from AI

        Returns:
            Formatted markdown
        """
        parts = []

        # Summary
        if notes_data.get("summary"):
            parts.append("## 📋 Summary\n")
            parts.append(f"{notes_data['summary']}\n")

        # Key Points
        if notes_data.get("key_points"):
            parts.append("## 🔑 Key Points\n")
            for i, point in enumerate(notes_data["key_points"], 1):
                parts.append(f"{i}. {point}")
            parts.append("")

        # Main Topics
        if notes_data.get("main_topics"):
            parts.append("## 🏷️ Main Topics\n")
            for topic in notes_data["main_topics"]:
                parts.append(f"- [[{topic}]]")
            parts.append("")

        # Vocabulary
        if notes_data.get("vocabulary"):
            parts.append("## 📚 Vocabulary & Concepts\n")
            for item in notes_data["vocabulary"]:
                term = item.get("term", "")
                definition = item.get("definition", "")
                parts.append(f"**{term}**: {definition}")
            parts.append("")

        # Action Items
        if notes_data.get("action_items"):
            parts.append("## ✅ Action Items\n")
            for item in notes_data["action_items"]:
                parts.append(f"- [ ] {item}")
            parts.append("")

        # Related Topics
        if notes_data.get("related_topics"):
            parts.append("## 🔗 Related Topics\n")
            for topic in notes_data["related_topics"]:
                parts.append(f"- [[{topic}]]")
            parts.append("")

        return "\n".join(parts)

    def export(
        self,
        transcript: Transcript,
        notes_data: Optional[dict] = None,
        filename: Optional[str] = None,
    ) -> Path:
        """Export transcript as Obsidian Markdown note.

        Args:
            transcript: Video transcript
            notes_data: Optional AI-generated notes
            filename: Optional custom filename

        Returns:
            Path to created note file
        """
        # Generate filename
        if not filename:
            base_name = self._sanitize_filename(transcript.video_info.title)
            date_str = datetime.now().strftime("%Y-%m-%d")
            filename = f"{base_name}_{date_str}.md"

        output_path = self.output_dir / filename

        # Create frontmatter
        fm = self._create_frontmatter(transcript, notes_data)

        # Create content
        content = self._create_note_content(transcript, notes_data)

        # Combine frontmatter and content
        post = frontmatter.Post(content, **fm)

        # Write file
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(frontmatter.dumps(post))

        return output_path
