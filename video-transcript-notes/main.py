#!/usr/bin/env python3
"""Video Transcript to Learning Notes - CLI Entry Point.

A tool for extracting video transcripts from YouTube and other platforms,
then using AI to generate structured learning notes in Obsidian or Notion format.
"""

import asyncio
import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn

from src.extractors import ExtractorFactory, Transcript
from src.exporters import ObsidianExporter, NotionExporter
from src.processors.ollama_client import OllamaClient, TranscriptProcessor
from src.utils.config import settings
from src.utils.messages import get_error, get_success
from src.utils import logger
from src.utils.exceptions import (
    UnsupportedURLError,
    TranscriptExtractionError,
    OllamaConnectionError,
    OllamaModelError,
    AIProcessingError,
    NetworkError,
)

app = typer.Typer(
    name="video-notes",
    help="Transform video transcripts into AI-powered learning notes",
    add_completion=False,
)

console = Console()


def print_banner():
    """Print application banner."""
    banner = """
============================================================
   视频转 AI 学习笔记工具
   将视频转换为 Obsidian/Notion 学习笔记
============================================================
    """
    console.print(Panel(banner, style="bold blue"))


@app.command()
def extract(
    url: str = typer.Argument(..., help="Video URL (YouTube, Bilibili, Vimeo, etc.)"),
    output_format: str = typer.Option(
        "obsidian",
        "--format", "-f",
        help="输出格式: obsidian 或 notion"
    ),
    output_file: Optional[str] = typer.Option(
        None,
        "--output", "-o",
        help="输出文件名 (用于 Obsidian 格式)"
    ),
    model: Optional[str] = typer.Option(
        None,
        "--model", "-m",
        help="使用的 Ollama 模型 (默认: qwen3:8b)"
    ),
    no_ai: bool = typer.Option(
        False,
        "--no-ai",
        help="跳过 AI 处理，仅导出原始字幕"
    ),
    languages: Optional[str] = typer.Option(
        None,
        "--languages", "-l",
        help="语言代码列表，用逗号分隔 (例如: 'en,zh-Hans')"
    ),
):
    """Extract transcript from video and generate learning notes.

    示例:
        video-notes extract https://youtube.com/watch?v=xxx --format obsidian
    """
    print_banner()

    # Parse languages
    lang_list = None
    if languages:
        lang_list = [l.strip() for l in languages.split(",")]

    # Run async extraction
    asyncio.run(extract_and_process(
        url=url,
        output_format=output_format,
        output_file=output_file,
        model=model,
        no_ai=no_ai,
        languages=lang_list,
    ))


async def extract_and_process(
    url: str,
    output_format: str,
    output_file: Optional[str],
    model: Optional[str],
    no_ai: bool,
    languages: Optional[list],
):
    """Main extraction and processing logic."""
    try:
        # Step 1: Extract transcript
        with console.status("[bold cyan][*] 正在提取字幕...", spinner="dots") as status:
            factory = ExtractorFactory(languages=languages)
            extractor = factory.get_extractor(url)

            console.print(f"[dim]平台: {extractor.__class__.__name__}[/dim]")
            transcript = await extractor.extract(url)

            video_info = transcript.video_info
            console.print(f"[green][OK][/green] 提取了 [bold]{len(transcript.segments)}[/bold] 条字幕片段")
            # Safely encode title for Windows console
            safe_title = video_info.title.encode('ascii', 'replace').decode('ascii')
            console.print(f"[dim]标题: {safe_title}[/dim]")
            console.print(f"[dim]时长: {video_info.duration}秒 | 语言: {transcript.language}[/dim]")

        # Step 2: Process with AI
        notes_data = None
        if not no_ai:
            # Initialize Ollama client
            ollama_client = OllamaClient(model=model)

            # Check connection
            with console.status("[bold cyan][*] 正在连接 Ollama...", spinner="dots"):
                if not ollama_client.check_connection():
                    console.print(f"[red][X][/red] {get_error('ollama_connection_failed')}")
                    console.print("[dim]运行: ollama serve[/dim]")
                    raise typer.Exit(1)

                available_models = ollama_client.list_models()
                if ollama_client.model not in available_models:
                    console.print(f"[yellow][!][/yellow] {get_error('model_not_found', model=ollama_client.model, models=', '.join(available_models))}")
                    console.print("[dim]下载模型: ollama pull <模型>[/dim]")

                console.print(f"[green][OK][/green] 已连接到 Ollama (模型: {ollama_client.model})")

            # Process transcript
            with console.status(f"[bold cyan][*] 正在生成学习笔记（可能需要一分钟）...", spinner="dots") as status:
                processor = TranscriptProcessor(client=ollama_client)
                notes_data = processor.generate_summary(transcript)

            console.print(f"[green][OK][/green] {get_success('ai_processing_complete')}")

        # Step 3: Export
        with console.status(f"[bold cyan][*] 正在导出为 {output_format}...", spinner="dots"):
            if output_format.lower() == "notion":
                exporter = NotionExporter()
                result_url = exporter.export(transcript, notes_data)
                console.print(f"[green][OK][/green] {get_success('notion_page_created', url=result_url)}")

            else:  # obsidian (default)
                exporter = ObsidianExporter()
                output_path = exporter.export(transcript, notes_data, output_file)
                # Safely encode path for Windows console
                safe_path = str(output_path).encode('ascii', 'replace').decode('ascii')
                console.print(f"[green][OK][/green] {get_success('note_created', path=safe_path)}")

        # Summary
        console.print("\n[bold green][*] 处理完成！[/bold green]")
        if notes_data:
            console.print(f"[dim]  - 生成了 {len(notes_data.get('key_points', []))} 个关键要点[/dim]")
            console.print(f"[dim]  - 找到了 {len(notes_data.get('vocabulary', []))} 个专业术语[/dim]")
            console.print(f"[dim]  - 创建了 {len(notes_data.get('action_items', []))} 个行动项[/dim]")

    except UnsupportedURLError as e:
        logger.error(f"不支持的 URL: {e}")
        console.print(f"[red][X] {get_error(e.message_key, **e.params)}")
        raise typer.Exit(1)
    except TranscriptExtractionError as e:
        logger.error(f"字幕提取失败: {e}")
        console.print(f"[red][X] {get_error(e.message_key, **e.params)}")
        raise typer.Exit(1)
    except OllamaConnectionError as e:
        logger.error(f"Ollama 连接失败: {e}")
        console.print(f"[red][X] {get_error(e.message_key, **e.params)}")
        raise typer.Exit(1)
    except OllamaModelError as e:
        logger.error(f"Ollama 模型错误: {e}")
        console.print(f"[red][X] {get_error(e.message_key, **e.params)}")
        raise typer.Exit(1)
    except AIProcessingError as e:
        logger.error(f"AI 处理失败: {e}")
        console.print(f"[red][X] {get_error(e.message_key, **e.params)}")
        raise typer.Exit(1)
    except NetworkError as e:
        logger.error(f"网络错误: {e}")
        console.print(f"[red][X] {get_error(e.message_key, **e.params)}")
        raise typer.Exit(1)
    except ValueError as e:
        logger.error(f"值错误: {e}")
        console.print(f"[red][X] {get_error('processing_error', error=str(e))}")
        raise typer.Exit(1)
    except KeyboardInterrupt:
        console.print("\n[yellow][!] 用户取消操作")
        raise typer.Exit(130)
    except Exception as e:
        logger.error(f"未预期的错误: {e}", exc_info=True)
        console.print(f"[red][X] {get_error('processing_error', error=str(e))}")
        raise typer.Exit(1)


@app.command()
def check():
    """Check system dependencies and configuration."""
    print_banner()

    all_good = True

    # Check Ollama
    console.print("\n[bold]正在检查 Ollama...[/bold]")
    ollama_client = OllamaClient()

    if ollama_client.check_connection():
        models = ollama_client.list_models()
        console.print(f"[green][OK][/green] Ollama 正在运行")
        console.print(f"[dim]  基础 URL: {ollama_client.base_url}[/dim]")
        console.print(f"[dim]  默认模型: {ollama_client.model}[/dim]")

        if models:
            console.print(f"[dim]  可用模型: {', '.join(models[:5])}")
            if len(models) > 5:
                console.print(f"[dim]  ... 还有 {len(models) - 5} 个")
        else:
            console.print("[yellow][!][/yellow] 未找到模型。运行: ollama pull qwen3:8b")
    else:
        console.print(f"[red][X][/red] {get_error('ollama_not_running')}")
        console.print("[dim]  启动方法: ollama serve[/dim]")
        all_good = False

    # Check Notion (optional)
    console.print("\n[bold]正在检查 Notion...[/bold]")
    if settings.notion_api_key:
        try:
            notion_exporter = NotionExporter()
            if notion_exporter.test_connection():
                console.print("[green][OK][/green] Notion API 连接正常")
            else:
                console.print("[yellow][!][/yellow] Notion API key 存在但连接失败")
        except Exception as e:
            console.print(f"[yellow][!][/yellow] Notion 错误: {e}")
    else:
        console.print("[dim]- Notion 未配置 (可选)[/dim]")

    # Check output directory
    console.print("\n[bold]正在检查输出目录...[/bold]")
    try:
        output_path = settings.ensure_output_dir()
        console.print(f"[green][OK][/green] 输出目录: {output_path}")
    except Exception as e:
        console.print(f"[red][X][/red] 无法创建输出目录: {e}")
        all_good = False

    # Summary
    console.print("\n" + "="*50)
    if all_good:
        console.print("[bold green][OK] 所有检查通过！可以开始使用。[/bold green]")
    else:
        console.print("[bold yellow][!] 部分检查失败。请修复上述问题。[/bold yellow]")

    raise typer.Exit(0 if all_good else 1)


@app.command()
def models():
    """List available Ollama models."""
    console.print("[bold]可用的 Ollama 模型[/bold]\n")

    ollama_client = OllamaClient()

    if not ollama_client.check_connection():
        console.print(f"[red][X][/red] {get_error('ollama_not_running')}")
        console.print("[dim]启动方法: ollama serve[/dim]")
        raise typer.Exit(1)

    models = ollama_client.list_models()

    if not models:
        console.print("[yellow]未找到模型。[/yellow]")
        console.print("\n[dim]下载模型:[/dim]")
        console.print("  ollama pull qwen3:8b")
        console.print("  ollama pull qwen2.5")
        console.print("  ollama pull mistral")
        raise typer.Exit(0)

    console.print(f"找到 {len(models)} 个模型:\n")

    for model in models:
        marker = " (默认)" if model == ollama_client.model else ""
        console.print(f"  - [cyan]{model}[/cyan]{marker}")


@app.command()
def version():
    """Show version information."""
    console.print("video-notes v1.0.0")
    console.print("[dim]视频转 AI 学习笔记工具[/dim]")


if __name__ == "__main__":
    app()
