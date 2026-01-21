# Tests

This directory contains the test suite for the video-transcript-notes project.

## Test Structure

```
tests/
├── __init__.py           # Test package init
├── conftest.py           # Pytest configuration and fixtures
├── test_base.py          # Tests for base classes (VideoInfo, Transcript, etc.)
├── test_utils.py         # Tests for utility modules (messages, exceptions, logging)
├── test_exporters.py     # Tests for exporters (Obsidian, Notion, JSON)
├── test_processors.py    # Tests for processors (OllamaClient, TranscriptProcessor)
└── README.md             # This file
```

## Running Tests

### Run all tests:
```bash
pytest
```

### Run with coverage report:
```bash
pytest --cov=src --cov-report=html
```

### Run specific test file:
```bash
pytest tests/test_utils.py
```

### Run specific test:
```bash
pytest tests/test_utils.py::TestMessages::test_get_error_existing_key
```

### Run only unit tests:
```bash
pytest -m unit
```

### Run only integration tests:
```bash
pytest -m integration
```

### Run tests without skipping slow tests:
```bash
pytest -m "not slow"
```

## Test Categories

- **Unit tests (`@pytest.mark.unit`)**: Fast tests that don't require external services
- **Integration tests (`@pytest.mark.integration`)**: Tests that may interact with external APIs
- **Slow tests (`@pytest.mark.slow`)**: Tests that take longer to run (e.g., full video processing)

## Fixtures

Available fixtures in `conftest.py`:

- `temp_dir`: Temporary directory for test outputs
- `mock_video_info`: Mock VideoInfo object
- `mock_transcript`: Mock Transcript object with sample data
- `mock_ollama_response`: Mock Ollama AI response
- `mock_settings`: Mock application settings
- `mock_ollama_client`: Mock OllamaClient instance

## Adding New Tests

1. Create a new test file or add to an existing one
2. Use appropriate test category markers
3. Follow the naming convention: `test_<functionality>_<aspect>`
4. Use fixtures from `conftest.py` where appropriate
5. Mock external dependencies (Ollama, YouTube API, etc.)

Example:
```python
import pytest

@pytest.mark.unit
class TestMyFeature:
    def test_my_functionality(self, mock_transcript):
        result = my_function(mock_transcript)
        assert result is not None
```

## Continuous Integration

These tests are designed to run in CI/CD pipelines:
- No external dependencies required for unit tests
- Fast execution time
- Clear output for debugging
