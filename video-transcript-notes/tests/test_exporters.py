"""Tests for exporter modules."""

import json
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

from src.exporters.obsidian import ObsidianExporter
from src.exporters.json_exporter import JSONExporter


@pytest.mark.unit
class TestObsidianExporter:
    """Tests for Obsidian exporter."""

    def test_export_creates_file(self, mock_transcript, mock_settings, temp_dir):
        """Test that export creates a markdown file."""
        exporter = ObsidianExporter()
        notes_data = {
            "summary": "Test summary",
            "key_points": ["Point 1", "Point 2"],
            "main_topics": ["Topic 1", "Topic 2"],
            "vocabulary": [],
            "action_items": [],
            "related_topics": []
        }

        output_path = exporter.export(mock_transcript, notes_data)
        assert output_path.exists()
        assert output_path.suffix == ".md"

    def test_export_has_frontmatter(self, mock_transcript, mock_settings, temp_dir):
        """Test that exported file has YAML frontmatter."""
        exporter = ObsidianExporter()
        notes_data = {
            "summary": "Test summary",
            "key_points": [],
            "main_topics": [],
            "vocabulary": [],
            "action_items": [],
            "related_topics": []
        }

        output_path = exporter.export(mock_transcript, notes_data)
        content = output_path.read_text(encoding="utf-8")

        assert content.startswith("---")
        assert "type: video-notes" in content
        assert "title:" in content
        assert "author:" in content
        assert "---" in content.split("\n")[3]  # Fourth line should close frontmatter

    def test_export_has_summary_section(self, mock_transcript, mock_settings, temp_dir):
        """Test that exported file has summary section."""
        exporter = ObsidianExporter()
        notes_data = {
            "summary": "This is a test summary of the video content.",
            "key_points": [],
            "main_topics": [],
            "vocabulary": [],
            "action_items": [],
            "related_topics": []
        }

        output_path = exporter.export(mock_transcript, notes_data)
        content = output_path.read_text(encoding="utf-8")

        assert "## 📋 Summary" in content or "## 📋 内容概述" in content
        assert "This is a test summary" in content

    def test_export_has_key_points(self, mock_transcript, mock_settings, temp_dir):
        """Test that exported file has key points."""
        exporter = ObsidianExporter()
        notes_data = {
            "summary": "",
            "key_points": ["First key point", "Second key point", "Third key point"],
            "main_topics": [],
            "vocabulary": [],
            "action_items": [],
            "related_topics": []
        }

        output_path = exporter.export(mock_transcript, notes_data)
        content = output_path.read_text(encoding="utf-8")

        assert "## 🔑 Key Points" in content or "## 🔑 关键要点" in content
        assert "First key point" in content
        assert "Second key point" in content

    def test_export_has_vocabulary(self, mock_transcript, mock_settings, temp_dir):
        """Test that exported file has vocabulary section."""
        exporter = ObsidianExporter()
        notes_data = {
            "summary": "",
            "key_points": [],
            "main_topics": [],
            "vocabulary": [
                {"term": "API", "definition": "Application Programming Interface"},
                {"term": "JSON", "definition": "JavaScript Object Notation"}
            ],
            "action_items": [],
            "related_topics": []
        }

        output_path = exporter.export(mock_transcript, notes_data)
        content = output_path.read_text(encoding="utf-8")

        assert "## 📚 Vocabulary" in content or "## 📚 专业术语" in content
        assert "**API**" in content
        assert "**JSON**" in content
        assert "Application Programming Interface" in content

    def test_export_has_action_items(self, mock_transcript, mock_settings, temp_dir):
        """Test that exported file has action items as checkboxes."""
        exporter = ObsidianExporter()
        notes_data = {
            "summary": "",
            "key_points": [],
            "main_topics": [],
            "vocabulary": [],
            "action_items": ["Learn Python", "Build a project"],
            "related_topics": []
        }

        output_path = exporter.export(mock_transcript, notes_data)
        content = output_path.read_text(encoding="utf-8")

        assert "## ✅ Action Items" in content or "## ✅ 行动建议" in content
        assert "- [ ] Learn Python" in content
        assert "- [ ] Build a project" in content

    def test_export_sanitize_filename(self, mock_transcript, mock_settings, temp_dir):
        """Test that filenames are sanitized."""
        exporter = ObsidianExporter()

        # Create a video info with invalid filename characters
        mock_transcript.video_info.title = "Test: Video/Name?With|Invalid>Characters"

        notes_data = {
            "summary": "",
            "key_points": [],
            "main_topics": [],
            "vocabulary": [],
            "action_items": [],
            "related_topics": []
        }

        output_path = exporter.export(mock_transcript, notes_data)

        # Check that invalid chars are replaced
        assert ":" not in output_path.name
        assert "/" not in output_path.name
        assert "?" not in output_path.name
        assert "|" not in output_path.name
        assert ">" not in output_path.name


@pytest.mark.unit
class TestJSONExporter:
    """Tests for JSON exporter."""

    def test_export_creates_json_file(self, mock_transcript, mock_settings, temp_dir):
        """Test that export creates a JSON file."""
        exporter = JSONExporter()
        notes_data = {
            "summary": "Test summary",
            "key_points": ["Point 1"],
        }

        output_path = exporter.export(mock_transcript, notes_data)
        assert output_path.exists()
        assert output_path.suffix == ".json"

    def test_export_has_video_info(self, mock_transcript, mock_settings, temp_dir):
        """Test that exported JSON has video info."""
        exporter = JSONExporter()
        notes_data = {"summary": "Test"}

        output_path = exporter.export(mock_transcript, notes_data)
        data = json.loads(output_path.read_text(encoding="utf-8"))

        assert "video_info" in data
        assert data["video_info"]["title"] == "Test Video Title"
        assert data["video_info"]["author"] == "Test Author"
        assert data["video_info"]["duration"] == 600
        assert data["video_info"]["url"] == "https://www.youtube.com/watch?v=test123"

    def test_export_has_formatted_duration(self, mock_transcript, mock_settings, temp_dir):
        """Test that exported JSON has formatted duration."""
        exporter = JSONExporter()
        notes_data = {"summary": "Test"}

        output_path = exporter.export(mock_transcript, notes_data)
        data = json.loads(output_path.read_text(encoding="utf-8"))

        assert "duration_formatted" in data["video_info"]
        # 600 seconds = 10 minutes
        assert "10m" in data["video_info"]["duration_formatted"]

    def test_export_has_transcript(self, mock_transcript, mock_settings, temp_dir):
        """Test that exported JSON has transcript data."""
        exporter = JSONExporter()
        notes_data = {"summary": "Test"}

        output_path = exporter.export(mock_transcript, notes_data)
        data = json.loads(output_path.read_text(encoding="utf-8"))

        assert "transcript" in data
        assert data["transcript"]["language"] == "en"
        assert data["transcript"]["is_auto_generated"] is False
        assert data["transcript"]["segment_count"] == 3
        assert len(data["transcript"]["segments"]) == 3

    def test_export_segments_have_timestamps(self, mock_transcript, mock_settings, temp_dir):
        """Test that transcript segments have formatted timestamps."""
        exporter = JSONExporter()
        notes_data = {"summary": "Test"}

        output_path = exporter.export(mock_transcript, notes_data)
        data = json.loads(output_path.read_text(encoding="utf-8"))

        segments = data["transcript"]["segments"]
        assert segments[0]["text"] == "Hello world"
        assert segments[0]["start_time"] == 0.0
        assert segments[0]["end_time"] == 2.0
        assert segments[0]["timestamp"] == "00:00:00"

    def test_export_has_notes(self, mock_transcript, mock_settings, temp_dir):
        """Test that exported JSON includes notes data."""
        exporter = JSONExporter()
        notes_data = {
            "summary": "Test summary",
            "key_points": ["Point 1", "Point 2"],
            "main_topics": ["Topic 1"],
            "vocabulary": [{"term": "Test", "definition": "A test"}],
            "action_items": ["Action 1"],
            "related_topics": ["Related 1"]
        }

        output_path = exporter.export(mock_transcript, notes_data)
        data = json.loads(output_path.read_text(encoding="utf-8"))

        assert "notes" in data
        assert data["notes"]["summary"] == "Test summary"
        assert len(data["notes"]["key_points"]) == 2
        assert data["notes"]["vocabulary"][0]["term"] == "Test"

    def test_export_has_generated_at(self, mock_transcript, mock_settings, temp_dir):
        """Test that exported JSON has generation timestamp."""
        exporter = JSONExporter()
        notes_data = {"summary": "Test"}

        output_path = exporter.export(mock_transcript, notes_data)
        data = json.loads(output_path.read_text(encoding="utf-8"))

        assert "generated_at" in data
        assert data["generated_at"] is not None

    def test_export_without_notes(self, mock_transcript, mock_settings, temp_dir):
        """Test export without notes data."""
        exporter = JSONExporter()

        output_path = exporter.export(mock_transcript, None)
        data = json.loads(output_path.read_text(encoding="utf-8"))

        # Should have video_info and transcript, but no notes
        assert "video_info" in data
        assert "transcript" in data
        assert "notes" not in data

    def test_format_duration(self, mock_transcript):
        """Test duration formatting."""
        exporter = JSONExporter()

        assert exporter._format_duration(3661) == "1h 1m 1s"
        assert exporter._format_duration(3600) == "1h 0m 0s"
        assert exporter._format_duration(60) == "1m 0s"
        assert exporter._format_duration(30) == "30s"

    def test_format_timestamp(self, mock_transcript):
        """Test timestamp formatting."""
        exporter = JSONExporter()

        assert exporter._format_timestamp(0) == "00:00:00"
        assert exporter._format_timestamp(3661) == "01:01:01"
        assert exporter._format_timestamp(65.5) == "00:01:05"

    def test_sanitize_filename(self, mock_transcript):
        """Test filename sanitization."""
        exporter = JSONExporter()

        # Test various invalid characters
        assert exporter._sanitize_filename('Test:File/Name') == "Test_File_Name"
        assert exporter._sanitize_filename('File<>:"|?*Name') == "File_______Name"
        assert exporter._sanitize_filename("a" * 150) == "a" * 100  # Length limit
