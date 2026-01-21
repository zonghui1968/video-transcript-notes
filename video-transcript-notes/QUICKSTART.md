# Quick Start Guide

Get started with Video Transcript to Learning Notes in 5 minutes.

## 1. Install Ollama

Download and install Ollama from https://ollama.com

Or use command line:
```bash
# macOS/Linux
curl -fsSL https://ollama.com/install.sh | sh

# Windows: Download installer from website
```

Start Ollama and pull a model:
```bash
ollama serve
ollama pull qwen3:8b
```

## 2. Install Python Dependencies

```bash
cd video-transcript-notes
pip install -r requirements.txt
```

## 3. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` if needed (defaults work for most cases).

## 4. Test Your Setup

```bash
python main.py check
```

You should see green checkmarks for Ollama and output directory.

## 5. Extract Your First Video

### GUI Mode (Recommended - 完全中文界面)

Launch the graphical interface:
```bash
python gui.py
```

Features:
- Beautiful Chinese interface (视频转学习笔记工具)
- Progress tracking with step indicators
- Custom output directory selection
- Three export formats: Obsidian, Notion, JSON

### Simple Mode (Interactive)

For an easy interactive experience, just run:

```bash
python process.py video https://www.youtube.com/watch?v=VIDEO_ID
```

You'll be prompted with questions:
- Use AI for learning notes? (Y/n)
- Which AI model? (shows available options)
- Output format? (Obsidian/Notion/JSON)

### Advanced Mode (Command-line Options)

```bash
python main.py extract https://www.youtube.com/watch?v=dQw4w9WgXcQ
```

This will:
1. Extract the transcript from YouTube
2. Process it with Ollama
3. Create a learning note in `./notes/` directory

## Common Commands

**Check what models are available**:
```bash
python main.py models
```

**Use a different model**:
```bash
python main.py extract <URL> --model llama3.2
```

**Export to Notion**:
```bash
python main.py extract <URL> --format notion
```

**Export to JSON** (NEW!):
```bash
python main.py extract <URL> --format json
```

**Raw transcript without AI**:
```bash
python main.py extract <URL> --no-ai
```

## Tips

- For Chinese videos: `python main.py extract <URL> --languages "zh-Hans"`
- For faster processing: Use a smaller model like `phi3`
- For better quality: Use a larger model like `qwen3:8b`
- The tool works offline once Ollama is running
- Use JSON export for programmatic processing and integration

## Next Steps

- Read [README.md](README.md) for detailed documentation
- Check [CHANGELOG.md](CHANGELOG.md) for recent updates
- Customize the output format in `config.yaml`
- Set up Notion integration for cloud-based notes

## Troubleshooting

**"Cannot connect to Ollama"**:
```bash
# Make sure Ollama is running
ollama serve
```

**"No subtitles found"**:
- Try a different video
- Some videos don't have subtitles

**"Model not found"**:
```bash
ollama pull qwen3:8b
```

**Performance issues**:
- Use a smaller AI model (e.g., `phi3` instead of `qwen3:8b`)
- The tool now uses connection pooling and caching for better performance

