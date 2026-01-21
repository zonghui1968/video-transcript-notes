"""Notion note exporter."""

from datetime import datetime
from typing import Optional, List

from notion_client import Client as NotionClient
from notion_client.errors import APIResponseError

from ..extractors.base import Transcript
from ..utils.config import settings


class NotionExporter:
    """Export transcripts to Notion."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        database_id: Optional[str] = None,
    ):
        """Initialize Notion exporter.

        Args:
            api_key: Notion API integration token
            database_id: Notion database ID
        """
        self.api_key = api_key or settings.notion_api_key
        self.database_id = database_id or settings.notion_database_id

        if not self.api_key:
            raise ValueError(
                "Notion API key not found. Set NOTION_API_KEY in .env or pass api_key parameter."
            )

        self.client = NotionClient(auth=self.api_key)

    def _format_duration(self, seconds: int) -> str:
        """Format duration in human-readable format."""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60

        if hours > 0:
            return f"{hours}h {minutes}m"
        elif minutes > 0:
            return f"{minutes}m"
        else:
            return f"{secs}s"

    def _create_page_title(self, title: str) -> dict:
        """Create Notion title block.

        Args:
            title: Page title

        Returns:
            Notion title property
        """
        return {
            "title": [
                {
                    "text": {
                        "content": title[:100]  # Notion limit
                    }
                }
            ]
        }

    def _create_rich_text(self, text: str) -> List[dict]:
        """Create Notion rich text blocks.

        Args:
            text: Text content

        Returns:
            List of rich text block objects
        """
        return [
            {
                "type": "text",
                "text": {
                    "content": text
                }
            }
        ]

    def _create_heading(self, text: str, level: int = 1) -> dict:
        """Create a heading block.

        Args:
            text: Heading text
            level: Heading level (1-3)

        Returns:
            Notion heading block
        """
        heading_types = {
            1: "heading_1",
            2: "heading_2",
            3: "heading_3"
        }

        return {
            "type": heading_types.get(level, "heading_1"),
            heading_types.get(level, "heading_1"): {
                "rich_text": self._create_rich_text(text)
            }
        }

    def _create_paragraph(self, text: str) -> dict:
        """Create a paragraph block.

        Args:
            text: Paragraph text

        Returns:
            Notion paragraph block
        """
        return {
            "type": "paragraph",
            "paragraph": {
                "rich_text": self._create_rich_text(text)
            }
        }

    def _create_bullet_list(self, items: List[str]) -> List[dict]:
        """Create bullet list blocks.

        Args:
            items: List of items

        Returns:
            List of Notion bullet blocks
        """
        blocks = []
        for item in items:
            blocks.append({
                "type": "bulleted_list_item",
                "bulleted_list_item": {
                    "rich_text": self._create_rich_text(item)
                }
            })
        return blocks

    def _create_numbered_list(self, items: List[str]) -> List[dict]:
        """Create numbered list blocks.

        Args:
            items: List of items

        Returns:
            List of Notion numbered blocks
        """
        blocks = []
        for item in items:
            blocks.append({
                "type": "numbered_list_item",
                "numbered_list_item": {
                    "rich_text": self._create_rich_text(item)
                }
            })
        return blocks

    def _create_to_do_list(self, items: List[str]) -> List[dict]:
        """Create to-do list blocks.

        Args:
            items: List of to-do items

        Returns:
            List of Notion to-do blocks
        """
        blocks = []
        for item in items:
            blocks.append({
                "type": "to_do",
                "to_do": {
                    "rich_text": self._create_rich_text(item),
                    "checked": False
                }
            })
        return blocks

    def _create_callout(self, text: str, emoji: str = "ℹ️") -> dict:
        """Create a callout block.

        Args:
            text: Callout text
            emoji: Emoji icon

        Returns:
            Notion callout block
        """
        return {
            "type": "callout",
            "callout": {
                "rich_text": self._create_rich_text(text),
                "icon": {"emoji": emoji}
            }
        }

    def _create_divider(self) -> dict:
        """Create a divider block.

        Returns:
            Notion divider block
        """
        return {"type": "divider", "divider": {}}

    def _build_page_content(
        self,
        transcript: Transcript,
        notes_data: Optional[dict] = None,
    ) -> List[dict]:
        """Build Notion page content blocks.

        Args:
            transcript: Video transcript
            notes_data: Optional AI-generated notes

        Returns:
            List of Notion blocks
        """
        blocks = []
        video_info = transcript.video_info

        # Video info callout
        info_text = (
            f"🎥 **{video_info.author}** | "
            f"⏱️ {self._format_duration(video_info.duration)} | "
            f"🌐 {transcript.language}"
        )
        blocks.append(self._create_callout(info_text, "📺"))

        # Description
        if video_info.description:
            desc = video_info.description[:500]
            if len(video_info.description) > 500:
                desc += "..."
            blocks.append(self._create_paragraph(f"*{desc}*"))

        blocks.append(self._create_divider())

        # AI-generated content
        if notes_data:
            # Summary
            if notes_data.get("summary"):
                blocks.append(self._create_heading("📋 Summary", 2))
                blocks.append(self._create_paragraph(notes_data["summary"]))

            # Key Points
            if notes_data.get("key_points"):
                blocks.append(self._create_heading("🔑 Key Points", 2))
                blocks.extend(self._create_numbered_list(notes_data["key_points"]))

            # Main Topics
            if notes_data.get("main_topics"):
                blocks.append(self._create_heading("🏷️ Main Topics", 2))
                blocks.extend(self._create_bullet_list(notes_data["main_topics"]))

            # Vocabulary
            if notes_data.get("vocabulary"):
                blocks.append(self._create_heading("📚 Vocabulary & Concepts", 2))
                for item in notes_data["vocabulary"]:
                    term = item.get("term", "")
                    definition = item.get("definition", "")
                    blocks.append(self._create_paragraph(f"**{term}**: {definition}"))

            # Action Items
            if notes_data.get("action_items"):
                blocks.append(self._create_heading("✅ Action Items", 2))
                blocks.extend(self._create_to_do_list(notes_data["action_items"]))

            # Related Topics
            if notes_data.get("related_topics"):
                blocks.append(self._create_heading("🔗 Related Topics", 2))
                blocks.extend(self._create_bullet_list(notes_data["related_topics"]))

            blocks.append(self._create_divider())

        # Transcript section
        blocks.append(self._create_heading("📝 Full Transcript", 2))

        # Add transcript in chunks (Notion has a 2000 character limit per block)
        current_text = ""
        for segment in transcript.segments:
            if len(current_text) + len(segment.text) > 1800:
                blocks.append(self._create_paragraph(current_text.strip()))
                current_text = ""
            current_text += " " + segment.text

        if current_text:
            blocks.append(self._create_paragraph(current_text.strip()))

        # Source link
        blocks.append(self._create_divider())
        blocks.append(self._create_paragraph(f"🔗 [Source Video]({video_info.url})"))

        return blocks

    def export(
        self,
        transcript: Transcript,
        notes_data: Optional[dict] = None,
        database_id: Optional[str] = None,
    ) -> str:
        """Export transcript to Notion.

        Args:
            transcript: Video transcript
            notes_data: Optional AI-generated notes
            database_id: Override database ID

        Returns:
            Created page URL

        Raises:
            APIResponseError: If Notion API call fails
        """
        db_id = database_id or self.database_id

        if not db_id:
            raise ValueError(
                "Notion database ID not found. Set NOTION_DATABASE_ID in .env or pass database_id parameter."
            )

        video_info = transcript.video_info

        # Create page properties
        properties = {
            "Name": self._create_page_title(video_info.title),
            "Author": {
                "rich_text": [{"text": {"content": video_info.author}}]
            },
            "URL": {
                "url": video_info.url
            },
            "Duration": {
                "rich_text": [{"text": {"content": self._format_duration(video_info.duration)}}]
            },
            "Language": {
                "select": {"name": transcript.language}
            },
            "Date": {
                "date": {"start": datetime.now().date().isoformat()}
            }
        }

        # Add tags from notes
        if notes_data and notes_data.get("main_topics"):
            properties["Topics"] = {
                "multi_select": [{"name": topic} for topic in notes_data["main_topics"][:5]]
            }

        # Create page
        try:
            page = self.client.pages.create(
                parent={"database_id": db_id},
                properties=properties,
                children=self._build_page_content(transcript, notes_data)
            )

            # Extract page ID from URL
            page_id = page["id"]
            page_url = f"https://notion.so/{page_id.replace('-', '')}"

            return page_url

        except APIResponseError as e:
            raise APIResponseError(
                f"Failed to create Notion page: {e.body.get('message', str(e))}"
            )

    def test_connection(self) -> bool:
        """Test Notion API connection.

        Returns:
            True if connection successful
        """
        try:
            self.client.users.me()
            return True
        except APIResponseError:
            return False
