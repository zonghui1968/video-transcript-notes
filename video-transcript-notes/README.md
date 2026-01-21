# Video Transcript to Learning Notes

Transform video transcripts from YouTube and other platforms into AI-powered learning notes in Obsidian, Notion, or JSON format.

## Features

- **Multi-platform Support**: YouTube, Bilibili, Vimeo, TED Talks, and more (via yt-dlp)
- **Local AI Processing**: Uses Ollama for privacy-friendly, cost-free AI processing
- **Multiple Output Formats**:
  - **Obsidian**: Markdown with YAML frontmatter, optimized for PKM workflows
  - **Notion**: Direct export to your Notion database
  - **JSON**: Structured JSON data for programmatic processing (NEW!)
- **Learning-Focused Output**:
  - Comprehensive summaries
  - Key points extraction
  - Vocabulary and concepts
  - Action items and takeaways
  - Related topics suggestions
- **Multi-language Support**:
  - Interface: Full Chinese (Simplified) localization for GUI and CLI (中文界面)
  - Content: English, Chinese (Simplified/Traditional), Japanese, Korean
- **Enhanced User Experience**:
  - Beautiful GUI with progress tracking
  - Custom output directory selection
  - Comprehensive error handling with Chinese error messages
  - Performance optimizations with connection pooling and caching

## Installation

### Prerequisites

1. **Python 3.9+**

2. **Ollama** (for local AI processing):
   ```bash
   # Download from https://ollama.com
   # Or install via command line
   ollama serve  # Start Ollama daemon
   ollama pull qwen3:8b  # Pull a model
   ```

3. **ffmpeg** (required by yt-dlp for some videos):
   ```bash
   # Windows: Download from https://ffmpeg.org
   # macOS: brew install ffmpeg
   # Ubuntu: sudo apt install ffmpeg
   ```

### Install Dependencies

```bash
cd video-transcript-notes
pip install -r requirements.txt
```

### Configuration

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` to configure settings:
   ```env
   # Ollama settings
   OLLAMA_BASE_URL=http://localhost:11434
   OLLAMA_MODEL=qwen3:8b

   # Notion (optional - only for Notion export)
   NOTION_API_KEY=your_token_here
   NOTION_DATABASE_ID=your_database_id_here
   ```

3. For Notion export, create a Notion integration at https://www.notion.so/my-integrations

## Usage

### GUI Mode (Simple & Beautiful)

Launch the graphical interface:

```bash
python gui.py
```

Features:
- 🎨 **Beautiful UI** with 3D-styled buttons
- 📝 **Easy URL input** with validation
- ⚙️ **Visual options** - format, AI model, output directory, etc.
- 📊 **Progress tracking** with step-by-step progress indicators
- 📂 **Custom output directory** - choose where to save your notes
- 🔄 **Model refresh** button to update available models
- 🌐 **Full Chinese interface** (视频转学习笔记工具)

How to use:
1. Paste the video URL
2. Choose output format (Obsidian/Notion/JSON)
3. Toggle AI processing on/off
4. Select AI model (if using AI)
5. (Optional) Choose custom output directory
6. Click "开始处理" (Process Video) button
7. View results in the notes folder

### Basic Usage

Extract transcript and generate learning notes:

```bash
python main.py extract https://www.youtube.com/watch?v=VIDEO_ID
```

This creates an Obsidian Markdown note in the `./notes` directory.

### Command Options

```bash
python main.py extract [OPTIONS] URL

Options:
  -f, --format [obsidian|notion|json]  Output format (default: obsidian)
  -o, --output FILENAME           Custom output filename (Obsidian only)
  -m, --model MODEL               Ollama model to use
  --no-ai                         Skip AI processing, raw transcript only
  -l, --languages LANGS           Comma-separated language codes (e.g., "en,zh-Hans")
```

### Simple Mode (Interactive)

For a more user-friendly experience, use the interactive mode:

```bash
python process.py video <YouTube_URL>
```

This will guide you through options with prompts:
- Whether to use AI processing
- Which AI model to use
- Output format (Obsidian/Notion)
- Custom filename (optional)

### Examples

**Export to Obsidian (default)**:
```bash
python main.py extract https://www.youtube.com/watch?v=xxx
```

**Export to Notion**:
```bash
python main.py extract https://www.youtube.com/watch?v=xxx --format notion
```

**Export to JSON**:
```bash
python main.py extract https://www.youtube.com/watch?v=xxx --format json
```

**Use specific Ollama model**:
```bash
python main.py extract https://www.youtube.com/watch?v=xxx --model qwen2.5
```

**Raw transcript without AI processing**:
```bash
python main.py extract https://www.youtube.com/watch?v=xxx --no-ai
```

**Specify preferred languages**:
```bash
python main.py extract https://www.youtube.com/watch?v=xxx --languages "zh-Hans,en"
```

### Other Commands

**Check system dependencies**:
```bash
python main.py check
```

**List available Ollama models**:
```bash
python main.py models
```

**Show version**:
```bash
python main.py version
```

## Output Format

### Obsidian Markdown

The generated note includes:

- **YAML frontmatter** with metadata (title, author, tags, topics)
- **Video information** section
- **AI-generated sections**:
  - Summary (2-3 paragraphs)
  - Key Points (numbered list)
  - Main Topics (wiki-links)
  - Vocabulary & Concepts
  - Action Items (checkboxes)
  - Related Topics (wiki-links)
- **Full transcript** (grouped by paragraphs)

Example structure:
```markdown
---
type: video-notes
title: "Introduction to Machine Learning"
author: "John Doe"
tags: [video, learning, machine-learning, ai]
topics: [Machine Learning, AI, Data Science]
created_at: "2024-01-15T10:30:00"
---

# Introduction to Machine Learning

## 📺 Video Information
- **Author**: John Doe
- **Duration**: 45m 30s
- **URL**: https://youtube.com/watch?v=xxx

---

## 📋 Summary
[AI-generated summary...]

## 🔑 Key Points
1. Machine learning is about teaching computers...
2. The three main types are supervised, unsupervised...
...

## 📚 Vocabulary & Concepts
**Algorithm**: A step-by-step procedure for solving problems...
**Training Data**: The dataset used to train a model...
...

## ✅ Action Items
- [ ] Practice building a simple classifier
- [ ] Read recommended papers
...
```

### JSON Export (NEW!)

JSON export provides structured data for programmatic processing:

```json
{
  "video_info": {
    "title": "Introduction to Machine Learning",
    "author": "John Doe",
    "duration": 2730,
    "duration_formatted": "45m 30s",
    "upload_date": "2024-01-15",
    "url": "https://youtube.com/watch?v=xxx",
    "thumbnail_url": "https://i.ytimg.com/vi/xxx/maxresdefault.jpg"
  },
  "transcript": {
    "language": "en",
    "is_auto_generated": false,
    "segment_count": 523,
    "segments": [
      {
        "text": "Hello and welcome to this video...",
        "start_time": 0.0,
        "end_time": 2.5,
        "timestamp": "00:00:00"
      }
    ]
  },
  "notes": {
    "summary": "This video covers the fundamentals...",
    "key_points": ["Point 1", "Point 2"],
    "main_topics": ["Topic 1", "Topic 2"],
    "vocabulary": [
      {
        "term": "Algorithm",
        "definition": "A step-by-step procedure..."
      }
    ],
    "action_items": ["Item 1", "Item 2"],
    "related_topics": ["Related 1", "Related 2"]
  },
  "generated_at": "2024-01-15T10:30:00.123456"
}
```

### Notion Export

Creates a new page in your Notion database with:
- Page properties (Name, Author, URL, Duration, Language, Date, Topics)
- Rich content blocks (headings, bullet lists, to-do lists, callouts)
- Organized sections matching Obsidian format
- Source video link

## Supported Platforms

| Platform | Status | Notes |
|----------|--------|-------|
| YouTube | ✅ Full support | Auto/manual subtitles |
| Bilibili | ✅ Full support | Chinese videos |
| Vimeo | ✅ Full support | If subtitles available |
| TED Talks | ✅ Full support | Transcripts usually available |
| Twitch | ⚠️ Partial | Depends on VOD |
| Dailymotion | ⚠️ Partial | If subtitles available |
| PeerTube | ⚠️ Partial | If subtitles available |

*More platforms available via yt-dlp*

## How It Works

1. **Extract**: Uses yt-dlp to fetch video metadata and transcript from the platform
2. **Process**: Sends transcript to Ollama for structured analysis
3. **Generate**: Creates learning-focused notes with summaries, key points, vocabulary
4. **Export**: Saves to Obsidian Markdown, Notion database, or JSON

## Project Structure

```
video-transcript-notes/
├── main.py                 # CLI entry point (advanced)
├── process.py              # Interactive CLI entry point
├── gui.py                  # GUI entry point (Tkinter)
├── config.yaml             # Configuration file
├── requirements.txt        # Python dependencies
├── pytest.ini              # Test configuration (NEW!)
├── .env.example            # Environment template
├── src/
│   ├── extractors/        # Video transcript extractors
│   │   ├── base.py        # Base classes
│   │   ├── youtube.py     # YouTube extractor (with caching)
│   │   ├── generic.py     # Generic yt-dlp extractor
│   │   └── factory.py     # Extractor factory
│   ├── processors/        # AI processing
│   │   └── ollama_client.py  # Ollama client (with connection pooling)
│   ├── exporters/         # Note exporters
│   │   ├── obsidian.py    # Obsidian Markdown exporter
│   │   ├── notion.py      # Notion exporter
│   │   └── json_exporter.py  # JSON exporter (NEW!)
│   └── utils/             # Utilities
│       ├── config.py      # Configuration management
│       ├── constants.py   # Application constants (NEW!)
│       ├── logging_config.py  # Logging system (NEW!)
│       ├── messages.py    # Chinese error/success messages (NEW!)
│       └── exceptions.py  # Custom exception hierarchy (NEW!)
├── tests/                  # Test suite (NEW!)
│   ├── conftest.py         # Pytest fixtures
│   ├── test_base.py        # Base class tests
│   ├── test_utils.py       # Utility tests
│   ├── test_exporters.py   # Exporter tests
│   ├── test_processors.py  # Processor tests
│   └── README.md           # Test documentation
├── notes/                  # Default output directory
├── logs/                   # Log files (auto-created)
├── README.md
├── QUICKSTART.md
└── CHANGELOG.md            # Changelog (NEW!)
```

## Testing (NEW!)

A comprehensive test suite is included using pytest.

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_utils.py

# Run only unit tests (fast)
pytest -m unit
```

### Test Coverage

- **Utility modules**: Message system, custom exceptions, logging
- **Exporters**: Obsidian, Notion, JSON export functionality
- **Processors**: Ollama client, transcript processor
- **Base classes**: VideoInfo, Transcript, TranscriptSegment

See [tests/README.md](tests/README.md) for detailed testing documentation.

## License

MIT

## Contributing

Contributions welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Ways to Contribute:
- Add support for new video platforms
- Add new export formats
- Improve AI prompts for better note generation
- Add tests for uncovered functionality
- Improve documentation
- Report bugs and request features

## Roadmap

- [ ] Support for more platforms
- [ ] Batch processing multiple videos
- [ ] Custom AI prompt templates
- [ ] Video chapter detection
- [ ] Timestamp linking
- [ ] Web UI
- [ ] Docker support
