#!/usr/bin/env python3
"""Interactive Video Transcript Processor - Simple Entry Point.

A user-friendly interface for processing video transcripts.
Just provide the URL and answer a few questions.
"""

import asyncio
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt

from src.extractors import ExtractorFactory
from src.exporters import ObsidianExporter, NotionExporter
from src.processors.ollama_client import OllamaClient, TranscriptProcessor
from src.utils.config import settings
from src.utils.messages import get_error, get_success
from src.utils import logger

app = typer.Typer(
    name="process",
    help="Simple video transcript processor - just provide a URL",
    add_completion=False,
)

console = Console()


def print_banner():
    """Print application banner."""
    banner = """
============================================================
   视频转学习笔记工具
   简单易用 - 只需提供视频链接即可
============================================================
    """
    console.print(Panel(banner, style="bold cyan"))


@app.callback()
def main():
    """Video transcript processor - simple mode."""
    print_banner()


@app.command()
def video(
    url: str = typer.Argument(..., help="Video URL (YouTube, Bilibili, Vimeo, etc.)"),
):
    """Process a video transcript into learning notes.

    Just provide the video URL and answer a few questions.
    """
    print_banner()

    # Step 1: Check if using AI
    use_ai = Confirm.ask("[bold cyan]使用 AI 生成学习笔记？[/bold cyan]", default=True)

    # Step 2: Select model if using AI
    model = None
    if use_ai:
        console.print("\n[bold]正在检查可用的 AI 模型...[/bold]")
        ollama_client = OllamaClient()

        if ollama_client.check_connection():
            available_models = ollama_client.list_models()
            if available_models:
                console.print(f"[dim]找到 {len(available_models)} 个模型:[/dim]")
                for i, m in enumerate(available_models[:5], 1):
                    marker = " (默认)" if m == settings.ollama_model else ""
                    console.print(f"  {i}. {m}{marker}")

                # Ask if user wants to change model
                if Confirm.ask("\n使用默认模型？", default=True):
                    model = settings.ollama_model
                else:
                    model = Prompt.ask(
                        "输入模型名称",
                        choices=available_models,
                        default=settings.ollama_model
                    )
            else:
                console.print("[yellow]未找到模型。运行: ollama pull qwen3:8b[/yellow]")
                use_ai = False
        else:
            console.print("[yellow]Ollama 未运行，已禁用 AI 功能。[/yellow]")
            console.print("[dim]启动方法: ollama serve[/dim]")
            use_ai = False

    # Step 3: Select format
    console.print("\n[bold]选择输出格式:[/bold]")
    console.print("  1. Obsidian Markdown (本地文件)")
    console.print("  2. Notion (云端数据库)")

    format_choice = Prompt.ask(
        "请选择",
        choices=["1", "2"],
        default="1"
    )
    output_format = "notion" if format_choice == "2" else "obsidian"

    # Step 4: Custom filename (Obsidian only)
    output_file = None
    if output_format == "obsidian":
        if Confirm.ask("\n[dim]使用自定义文件名？[/dim]", default=False):
            output_file = Prompt.ask("输入文件名", default="")

    # Run processing
    asyncio.run(process_video(
        url=url,
        use_ai=use_ai,
        model=model,
        output_format=output_format,
        output_file=output_file,
    ))


async def process_video(
    url: str,
    use_ai: bool,
    model: Optional[str],
    output_format: str,
    output_file: Optional[str],
):
    """Process the video."""
    try:
        # Step 1: Extract transcript
        console.print("\n[bold cyan][步骤 1/3] 正在提取字幕...[/bold cyan]")
        with console.status("[dim]正在下载视频信息和字幕...[/dim]", spinner="dots"):
            factory = ExtractorFactory()
            extractor = factory.get_extractor(url)
            transcript = await extractor.extract(url)

            video_info = transcript.video_info
            console.print(f"[green][OK][/green] {get_success('transcript_extracted', count=len(transcript.segments))}")
            safe_title = video_info.title.encode('ascii', 'replace').decode('ascii')
            console.print(f"[dim]标题: {safe_title}[/dim]")
            console.print(f"[dim]时长: {video_info.duration}秒[/dim]")

        # Step 2: Process with AI
        notes_data = None
        if use_ai:
            console.print("\n[bold cyan][步骤 2/3] 正在生成学习笔记...[/bold cyan]")
            with console.status("[dim]AI 正在分析字幕内容...[/dim]", spinner="dots"):
                ollama_client = OllamaClient(model=model)
                processor = TranscriptProcessor(client=ollama_client)
                notes_data = processor.generate_summary(transcript)

            console.print(f"[green][OK][/green] {get_success('ai_processing_complete')}")
            console.print(f"[dim]  - {len(notes_data.get('key_points', []))} 个关键要点[/dim]")
            console.print(f"[dim]  - {len(notes_data.get('vocabulary', []))} 个专业术语[/dim]")
            console.print(f"[dim]  - {len(notes_data.get('action_items', []))} 个行动项[/dim]")
        else:
            console.print("\n[bold cyan][步骤 2/3] 已跳过（未使用 AI 处理）[/bold cyan]")

        # Step 3: Export
        console.print("\n[bold cyan][步骤 3/3] 正在导出笔记...[/bold cyan]")
        with console.status(f"[dim]正在创建 {output_format} 笔记...[/dim]", spinner="dots"):
            if output_format == "notion":
                exporter = NotionExporter()
                result_url = exporter.export(transcript, notes_data)
                console.print(f"[green][OK][/green] {get_success('notion_page_created', url=result_url)}")
            else:
                exporter = ObsidianExporter()
                output_path = exporter.export(transcript, notes_data, output_file)
                safe_path = str(output_path).encode('ascii', 'replace').decode('ascii')
                console.print(f"[green][OK][/green] {get_success('note_created', path=safe_path)}")

        # Summary
        console.print("\n" + "="*50)
        console.print("[bold green][成功!] 视频处理完成！[/bold green]")
        console.print("="*50 + "\n")

    except ValueError as e:
        logger.error(f"处理出错: {e}")
        console.print(f"\n[red][错误] {get_error('processing_error', error=str(e))}[/red]")
        raise typer.Exit(1)
    except KeyboardInterrupt:
        console.print("\n\n[yellow][已取消] 用户停止操作[/yellow]")
        raise typer.Exit(130)
    except Exception as e:
        logger.error(f"处理出错: {e}")
        console.print(f"\n[red][错误] {get_error('processing_error', error=str(e))}[/red]")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
