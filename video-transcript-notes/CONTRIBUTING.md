# Contributing to Video Transcript to Learning Notes

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Development Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd video-transcript-notes
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up pre-commit hooks** (optional but recommended):
   ```bash
   pip install pre-commit
   pre-commit install
   ```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run only unit tests
pytest -m unit

# Run specific test file
pytest tests/test_utils.py
```

## Code Style

- **Python**: Follow PEP 8 style guide
- **Type Hints**: Use type hints for function signatures
- **Docstrings**: Use Google-style docstrings
- **Imports**: Group imports (standard library, third-party, local)

Example:
```python
"""Module docstring describing the purpose."""

from pathlib import Path
from typing import Optional

import requests
from pydantic import Field

from .base import BaseClass


class MyClass:
    """A class for doing something.

    Attributes:
        value: An important value
    """

    def __init__(self, value: str) -> None:
        """Initialize the class.

        Args:
            value: The initial value
        """
        self.value = value

    def process(self, data: Optional[dict] = None) -> str:
        """Process some data.

        Args:
            data: Optional data dictionary

        Returns:
            Processed string result

        Raises:
            ValueError: If data is invalid
        """
        if data is None:
            data = {}
        # Implementation here
        return str(data)
```

## Adding New Features

1. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**:
   - Add tests for new functionality
   - Update documentation (README, CHANGELOG)
   - Follow existing code patterns

3. **Test your changes**:
   ```bash
   pytest
   ```

4. **Commit your changes**:
   ```bash
   git add .
   git commit -m "feat: add new feature description"
   ```

## Commit Message Convention

Follow conventional commits:

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style changes (formatting, etc.)
- `refactor:` Code refactoring
- `test:` Adding or updating tests
- `chore:` Maintenance tasks

Examples:
```
feat: add support for JSON export format
fix: resolve encoding issues in GUI progress display
docs: update README with new features
test: add tests for JSONExporter
```

## Adding New Extractors

To add support for a new video platform:

1. Create a new extractor class in `src/extractors/`:

```python
"""Platform extractor."""

from typing import List
from .base import BaseExtractor, Transcript


class PlatformExtractor(BaseExtractor):
    """Extractor for Platform.com videos."""

    def can_handle(self, url: str) -> bool:
        """Check if URL is from Platform.com."""
        return "platform.com" in url

    async def extract(self, url: str) -> Transcript:
        """Extract transcript from Platform URL."""
        # Implementation
        pass

    def get_video_info(self, url: str):
        """Get video info."""
        # Implementation
        pass
```

2. Register the extractor in `src/extractors/factory.py`:

```python
from .platform_extractor import PlatformExtractor

# In __init__
self._extractors = [
    YouTubeExtractor(languages=self.languages),
    PlatformExtractor(languages=self.languages),
    GenericExtractor(languages=self.languages),
]
```

## Adding New Export Formats

To add a new export format:

1. Create a new exporter in `src/exporters/`:

```python
"""Format exporter."""

from pathlib import Path
from typing import Optional
from ..extractors.base import Transcript


class FormatExporter:
    """Export transcript to Format."""

    def export(
        self,
        transcript: Transcript,
        notes_data: Optional[dict],
        output_file: Optional[str] = None
    ) -> Path:
        """Export transcript to format."""
        # Implementation
        pass
```

2. Add format to constants:

```python
# src/utils/constants.py
class ExportFormat(str, Enum):
    OBSIDIAN = "obsidian"
    NOTION = "notion"
    JSON = "json"
    YOUR_FORMAT = "your_format"  # NEW
```

3. Export from `src/exporters/__init__.py`:

```python
from .your_format_exporter import YourFormatExporter

__all__ = [
    "ObsidianExporter",
    "NotionExporter",
    "JSONExporter",
    "YourFormatExporter",
]
```

## Questions?

Feel free to open an issue for questions or discussion about potential contributions.
