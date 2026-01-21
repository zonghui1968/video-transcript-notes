"""Tests for base classes and data structures."""

import pytest
from datetime import datetime

from src.extractors.base import VideoInfo, Transcript, TranscriptSegment


@pytest.mark.unit
class TestVideoInfo:
    """Tests for VideoInfo dataclass."""

    def test_create_video_info(self):
        """Test creating a VideoInfo object."""
        info = VideoInfo(
            title="Test Title",
            description="Test Description",
            author="Test Author",
            duration=600,
            upload_date="2024-01-15",
            url="https://example.com/video",
            thumbnail_url="https://example.com/thumb.jpg"
        )

        assert info.title == "Test Title"
        assert info.author == "Test Author"
        assert info.duration == 600
        assert info.upload_date == "2024-01-15"

    def test_video_info_with_optional_fields(self):
        """Test VideoInfo with None values."""
        info = VideoInfo(
            title="Test",
            description=None,
            author="Author",
            duration=100,
            upload_date=None,
            url="https://example.com",
            thumbnail_url=None
        )

        assert info.description is None
        assert info.upload_date is None
        assert info.thumbnail_url is None


@pytest.mark.unit
class TestTranscriptSegment:
    """Tests for TranscriptSegment dataclass."""

    def test_create_segment(self):
        """Test creating a transcript segment."""
        segment = TranscriptSegment(
            text="Hello world",
            start_time=0.0,
            end_time=2.5
        )

        assert segment.text == "Hello world"
        assert segment.start_time == 0.0
        assert segment.end_time == 2.5

    def test_segment_duration(self):
        """Test calculating segment duration."""
        segment = TranscriptSegment(
            text="Test",
            start_time=5.0,
            end_time=10.0
        )

        duration = segment.end_time - segment.start_time
        assert duration == 5.0


@pytest.mark.unit
class TestTranscript:
    """Tests for Transcript dataclass."""

    def test_create_transcript(self, mock_video_info):
        """Test creating a transcript."""
        segments = [
            TranscriptSegment(text="First", start_time=0.0, end_time=1.0),
            TranscriptSegment(text="Second", start_time=1.0, end_time=2.0),
        ]

        transcript = Transcript(
            video_info=mock_video_info,
            language="en",
            is_auto_generated=False,
            segments=segments
        )

        assert transcript.language == "en"
        assert transcript.is_auto_generated is False
        assert len(transcript.segments) == 2
        assert transcript.video_info.title == "Test Video Title"

    def test_transcript_empty_segments(self, mock_video_info):
        """Test transcript with no segments."""
        transcript = Transcript(
            video_info=mock_video_info,
            language="en",
            is_auto_generated=True,
            segments=[]
        )

        assert len(transcript.segments) == 0

    def test_transcript_with_multiple_segments(self, mock_video_info):
        """Test transcript with many segments."""
        segments = [
            TranscriptSegment(text=f"Segment {i}", start_time=float(i), end_time=float(i+1))
            for i in range(100)
        ]

        transcript = Transcript(
            video_info=mock_video_info,
            language="zh-Hans",
            is_auto_generated=True,
            segments=segments
        )

        assert len(transcript.segments) == 100
        assert transcript.segments[0].text == "Segment 0"
        assert transcript.segments[99].text == "Segment 99"

    def test_transcript_segment_iteration(self, mock_transcript):
        """Test iterating over transcript segments."""
        texts = [seg.text for seg in mock_transcript.segments]

        assert texts == ["Hello world", "This is a test", "End of test"]
