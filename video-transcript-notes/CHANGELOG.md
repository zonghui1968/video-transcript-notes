# Changelog

All notable changes to the Video Transcript to Learning Notes project will be documented in this file.

## [Unreleased] - 2025-01

### Added - Iteration 10: Final Polish & Review
- **CONTRIBUTING.md**: Comprehensive contribution guidelines
  - Development setup instructions
  - Code style guidelines (PEP 8, type hints, docstrings)
  - Commit message conventions (conventional commits)
  - Guidelines for adding new extractors and export formats
- **Documentation Updates**: Final review of all documentation for consistency

### Changed - Iteration 10: Final Polish & Review
- **README.md**: Updated project structure to include constants.py
- **CHANGELOG.md**: Added Iteration 9 and 10 entries

### Added - Iteration 9: Code Quality & Refactoring
- **Constants Module**: New `src/utils/constants.py` with centralized application constants
  - ExportFormat enum for type-safe format selection
  - ProgressStep enum for GUI progress messages
  - Ollama, transcript processing, and caching constants
  - URL patterns for supported platforms
  - Filename sanitization constants
- **Enhanced Factory**: ExtractorFactory now has `register_extractor()` method for custom extractors
- **Settings Validation**: Added field validators for format and log level
- **Type Hints**: Improved type hints across factory.py and config.py
- **Updated Utils Exports**: constants and messages now exported from utils module

### Changed - Iteration 9: Code Quality & Refactoring
- **Configuration**: Using SettingsConfigDict (Pydantic v2) instead of Config inner class
- **Default Values**: Using constants from constants.py instead of magic numbers
- **Return Type Annotations**: Added explicit return types to factory methods
- **Documentation**: Enhanced docstrings with Returns and Raises sections

### Added - Iteration 6: Feature Enhancements
- **JSON Export Format**: New JSONExporter for structured data export
  - Exports video info, transcript segments, and AI-generated notes
  - Includes formatted timestamps and durations
  - Metadata generation timestamp
- **Custom Output Directory**: GUI now allows users to select where to save notes
  - Browse button for directory selection
  - Displays current output directory path
  - Remembers user's last selected directory
- **Three Export Formats**: Obsidian Markdown, Notion, and JSON

### Changed - Iteration 5: Performance Optimization
- **Connection Pooling**: OllamaClient now uses shared session with HTTPAdapter
  - Up to 10 connection pools cached
  - Automatic retry with exponential backoff for failed requests
  - Retry strategy for status codes 429, 500, 502, 503, 504
- **Model List Caching**: `list_models()` now cached with @lru_cache to avoid repeated API calls
- **Video Info Caching**: YouTube video info cached by video_id (up to 32 videos)
- **Optimized Transcript Preparation**: Single string join() instead of repeated concatenation
- **Inline Timestamp Formatting**: Reduced function call overhead in transcript processing loop
- **Increased Context Limit**: Transcript max_length increased from 12000 to 16000 characters
- **AI Context Window**: Added num_ctx=4096 parameter for better AI context handling

### Added - Iteration 4: Error Handling Robustness
- **Custom Exception Hierarchy**: New `src/utils/exceptions.py` with specialized exception types
  - `VideoTranscriptError` - Base exception with message_key
  - `UnsupportedURLError` - Invalid or unsupported URLs
  - `TranscriptExtractionError` - Subtitle extraction failures
  - `NoSubtitlesError` - No available subtitles
  - `OllamaConnectionError` - Ollama connection issues
  - `OllamaModelError` - Model not found or failed
  - `AIProcessingError` - AI processing failures
  - `FileCreationError` - File creation issues
  - `NotionAPIError` - Notion API failures
  - `NetworkError` - Network operation failures
- **Enhanced Exception Handling**: main.py and gui.py now catch specific exceptions
- **Improved Logging**: All exceptions logged with exc_info for debugging

### Changed - Iteration 3: CLI Improvements
- **Full Chinese Localization** for both process.py and main.py:
  - process.py (Interactive CLI):
    - Banner: "视频转学习笔记工具"
    - All prompts in Chinese
    - Step indicators: "[步骤 1/3] 正在提取字幕..."
    - Success/error messages in Chinese
  - main.py (Advanced CLI):
    - Banner: "视频转 AI 学习笔记工具"
    - Command help text in Chinese
    - Status messages in Chinese
    - check/models commands in Chinese
- **Centralized Message System**: Uses src/utils/messages.py for all user-facing messages
- **Better Prompts**: Clearer options and user interaction flow
- **Improved Error Handling**: Better error messages with context

### Added - Iteration 2: GUI Enhancements
- **ToolTip Class**: Hover tooltips for UI elements
- **Enhanced ProgressWindow**: Step-by-step progress tracking with visual indicators
  - 5 steps with checkmarks and progress bar
  - Real-time percentage display
- **Full Chinese Localization**: All GUI elements now in Chinese
  - Window title: "视频转学习笔记工具"
  - All buttons, labels, and messages in Chinese
  - Help dialog in Chinese
- **Better Error Messages**: Uses centralized Chinese message system
- **Improved Status Bar**: Shows Chinese status messages
- **Better Help Dialog**: Comprehensive Chinese help text

### Added - Iteration 1: Code Quality & Infrastructure
- **Comprehensive Logging System**: New `src/utils/logging_config.py`
  - Console and file logging
  - UTF-8 encoding support
  - Configurable log levels
  - Auto-created logs directory
- **Chinese Message System**: New `src/utils/messages.py`
  - Centralized error messages
  - Centralized success messages
  - get_error() and get_success() helper functions
  - Message formatting with parameters
- **Updated Module Exports**: src/utils/__init__.py exports new modules

## [1.0.0] - 2024-12-20

### Initial Release
- Multi-platform video transcript extraction (YouTube, Bilibili, Vimeo, TED)
- Ollama integration for local AI processing
- Obsidian Markdown export with YAML frontmatter
- Notion database export
- GUI with Tkinter
- Interactive CLI (process.py)
- Advanced CLI (main.py) with typer
- Configurable settings with Pydantic
- Multi-language subtitle support
- AI-generated learning notes (summary, key points, vocabulary, action items)
