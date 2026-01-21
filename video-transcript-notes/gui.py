#!/usr/bin/env python3
"""Video Transcript Notes - GUI Application.

A simple and beautiful GUI with 3D button effects for processing video transcripts.
"""

import asyncio
import os
import threading
import webbrowser
from pathlib import Path
from tkinter import (
    Tk,
    ttk,
    messagebox,
    filedialog,
)
import tkinter as tk
from typing import Optional

from src.extractors import ExtractorFactory
from src.exporters import ObsidianExporter, NotionExporter, JSONExporter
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
import os


class ToolTip:
    """A tooltip widget for showing helpful hints on hover."""

    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip_window = None
        self.widget.bind("<Enter>", self.show_tip)
        self.widget.bind("<Leave>", self.hide_tip)

    def show_tip(self, event=None):
        """Show the tooltip."""
        if self.tip_window or not self.text:
            return

        x, y, cx, cy = self.widget.bbox("insert")
        x = x + self.widget.winfo_rootx() + 25
        y = y + self.widget.winfo_rooty() + 20

        self.tip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")

        label = tk.Label(
            tw,
            text=self.text,
            justify="left",
            background="#34495E",
            foreground="#ECF0F1",
            relief="solid",
            borderwidth=1,
            font=("Segoe UI", 9),
            padx=8,
            pady=4
        )
        label.pack(ipadx=1)

    def hide_tip(self, event=None):
        """Hide the tooltip."""
        tw = self.tip_window
        self.tip_window = None
        if tw:
            tw.destroy()


class StyledButton(tk.Canvas):
    """A 3D-styled button component."""

    def __init__(
        self,
        parent,
        text="",
        command=None,
        width=200,
        height=45,
        bg_color="#4A90E2",
        hover_color="#357ABD",
        text_color="white",
        font_size=12,
        corner_radius=8,
        **kwargs
    ):
        super().__init__(
            parent,
            width=width,
            height=height,
            highlightthickness=0,
            bg=parent.cget("bg"),
            **kwargs
        )

        self.command = command
        self.width = width
        self.height = height
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.current_bg = bg_color
        self.corner_radius = corner_radius
        self.pressed = False

        # Draw initial button
        self.draw_button(text, font_size)

        # Bind events
        self.bind("<Button-1>", self.on_click)
        self.bind("<ButtonRelease-1>", self.on_release)
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)

    def draw_button(self, text, font_size):
        """Draw the button with 3D effect."""
        self.delete("all")

        # Shadow (for 3D effect)
        shadow_offset = 3
        self.rounded_rect(
            shadow_offset,
            shadow_offset,
            self.width - shadow_offset,
            self.height - shadow_offset,
            self.corner_radius,
            fill="#2C3E50",
            outline=""
        )

        # Main button (offset when pressed)
        offset = 3 if self.pressed else 0
        self.rounded_rect(
            offset,
            offset,
            self.width - offset,
            self.height - offset,
            self.corner_radius,
            fill=self.current_bg,
            outline=""
        )

        # Highlight (top edge for 3D effect)
        if not self.pressed:
            self.rounded_rect(
                offset,
                offset,
                self.width - offset,
                offset + 5,
                self.corner_radius,
                fill="#5BA0F2",
                outline=""
            )

        # Text
        self.create_text(
            self.width / 2 + offset,
            self.height / 2 + offset,
            text=text,
            fill=self.text_color,
            font=("Segoe UI", font_size, "bold"),
            tags="text"
        )

    def rounded_rect(self, x1, y1, x2, y2, r, **kwargs):
        """Draw a rounded rectangle."""
        points = [
            x1 + r, y1,
            x1 + r, y1,
            x2 - r, y1,
            x2 - r, y1,
            x2, y1,
            x2, y1 + r,
            x2, y1 + r,
            x2, y2 - r,
            x2, y2 - r,
            x2, y2,
            x2 - r, y2,
            x2 - r, y2,
            x1 + r, y2,
            x1 + r, y2,
            x1, y2,
            x1, y2 - r,
            x1, y2 - r,
            x1, y1 + r,
            x1, y1 + r,
            x1, y1,
        ]
        return self.create_polygon(points, smooth=True, **kwargs)

    def on_click(self, event):
        """Handle button click."""
        self.pressed = True
        self.draw_button(self.itemcget("text", "text"), 12)

    def on_release(self, event):
        """Handle button release."""
        self.pressed = False
        self.draw_button(self.itemcget("text", "text"), 12)
        if self.command:
            self.command()

    def on_enter(self, event):
        """Handle mouse enter."""
        self.current_bg = self.hover_color
        self.pressed = False
        self.draw_button(self.itemcget("text", "text"), 12)

    def on_leave(self, event):
        """Handle mouse leave."""
        self.current_bg = self.bg_color
        self.pressed = False
        self.draw_button(self.itemcget("text", "text"), 12)


class ProgressWindow(tk.Toplevel):
    """Progress window for long operations with step-by-step tracking."""

    # Processing steps
    STEPS = [
        "正在提取视频信息...",
        "正在获取字幕内容...",
        "正在使用AI生成学习笔记...",
        "正在创建笔记文件...",
        "处理完成！"
    ]

    def __init__(self, parent, title="Processing..."):
        super().__init__(parent)
        self.title(title)
        self.geometry("550x350")
        self.resizable(False, False)
        self.configure(bg="#2C3E50")

        # Center on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 550) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 350) // 2
        self.geometry(f"550x350+{x}+{y}")

        # Make modal
        self.transient(parent)
        self.grab_set()

        self.current_step = 0
        self.create_widgets()
        self.log_text = []

    def create_widgets(self):
        """Create progress window widgets."""
        # Title
        tk.Label(
            self,
            text="正在处理视频",
            font=("Segoe UI", 16, "bold"),
            bg="#2C3E50",
            fg="white"
        ).pack(pady=(20, 15))

        # Step indicators
        self.step_frame = tk.Frame(self, bg="#2C3E50")
        self.step_frame.pack(pady=(0, 15))

        self.step_labels = []
        self.step_indicators = []

        for i, step in enumerate(self.STEPS, 1):
            step_row = tk.Frame(self.step_frame, bg="#2C3E50")
            step_row.pack(fill="x", pady=3)

            # Step number indicator
            indicator = tk.Label(
                step_row,
                text=str(i),
                width=3,
                font=("Segoe UI", 9, "bold"),
                bg="#34495E",
                fg="#7F8C8D"
            )
            indicator.pack(side="left", padx=(0, 10))
            self.step_indicators.append(indicator)

            # Step description
            label = tk.Label(
                step_row,
                text=step,
                font=("Segoe UI", 10),
                bg="#2C3E50",
                fg="#7F8C8D",
                anchor="w"
            )
            label.pack(side="left", fill="x")
            self.step_labels.append(label)

        # Progress bar
        self.progress = ttk.Progressbar(
            self,
            orient="horizontal",
            length=450,
            mode="determinate",
            maximum=100
        )
        self.progress.pack(pady=10)

        # Current status label
        self.status_label = tk.Label(
            self,
            text="准备开始...",
            font=("Segoe UI", 11, "bold"),
            bg="#2C3E50",
            fg="#3498DB"
        )
        self.status_label.pack(pady=5)

        # Log text
        self.log = tk.Text(
            self,
            height=4,
            width=60,
            font=("Consolas", 8),
            bg="#34495E",
            fg="#ECF0F1",
            insertbackground="white",
            relief="flat",
            padx=10,
            pady=8
        )
        self.log.pack(pady=(10, 5))

    def set_step(self, step_index: int):
        """Set current step (0-indexed)."""
        if 0 <= step_index < len(self.STEPS):
            self.current_step = step_index

            # Update step indicators
            for i, (indicator, label) in enumerate(zip(self.step_indicators, self.step_labels)):
                if i < step_index:
                    # Completed steps
                    indicator.config(bg="#27AE60", fg="white")
                    label.config(fg="#27AE60")
                elif i == step_index:
                    # Current step
                    indicator.config(bg="#3498DB", fg="white")
                    label.config(fg="#3498DB")
                else:
                    # Pending steps
                    indicator.config(bg="#34495E", fg="#7F8C8D")
                    label.config(fg="#7F8C8D")

            # Update progress bar
            progress = (step_index + 1) / len(self.STEPS) * 100
            self.progress['value'] = progress

            # Update status
            self.status_label.config(text=self.STEPS[step_index])

    def update_status(self, message):
        """Update status message."""
        self.log_message(message)

    def log_message(self, message):
        """Add message to log."""
        self.log.insert("end", f"> {message}\n")
        self.log.see("end")

    def close(self):
        """Close the progress window."""
        self.progress.stop()
        self.destroy()


class VideoNotesGUI:
    """Main GUI application."""

    def __init__(self):
        self.root = Tk()
        self.root.title("视频转学习笔记工具")
        self.root.geometry("700x700")
        self.root.resizable(False, False)
        self.root.configure(bg="#ECF0F1")

        # Variables
        self.url_var = tk.StringVar()
        self.format_var = tk.StringVar(value="obsidian")
        self.model_var = tk.StringVar(value=str(settings.ollama_model))
        self.use_ai_var = tk.BooleanVar(value=True)
        self.output_file_var = tk.StringVar()
        self.output_dir_var = tk.StringVar(value=str(settings.ensure_output_dir()))

        self.setup_ui()

    def setup_ui(self):
        """Setup the user interface."""
        # Header
        self.create_header()

        # Main content frame
        main_frame = tk.Frame(self.root, bg="#ECF0F1")
        main_frame.pack(expand=True, fill="both", padx=40, pady=20)

        # Input section
        self.create_input_section(main_frame)

        # Options section
        self.create_options_section(main_frame)

        # Buttons section
        self.create_buttons_section(main_frame)

    def create_header(self):
        """Create the header."""
        header_frame = tk.Frame(self.root, bg="#2C3E50", height=80)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        tk.Label(
            header_frame,
            text="视频转学习笔记工具",
            font=("Segoe UI", 20, "bold"),
            bg="#2C3E50",
            fg="white"
        ).pack(pady=20)

    def create_input_section(self, parent):
        """Create input section."""
        # URL input
        input_frame = tk.Frame(parent, bg="#ECF0F1")
        input_frame.pack(fill="x", pady=(0, 20))

        tk.Label(
            input_frame,
            text="视频链接 (Video URL):",
            font=("Segoe UI", 11, "bold"),
            bg="#ECF0F1",
            fg="#2C3E50"
        ).pack(anchor="w")

        url_entry = tk.Entry(
            input_frame,
            textvariable=self.url_var,
            font=("Segoe UI", 11),
            relief="flat"
        )
        url_entry.pack(fill="x", pady=(5, 0), ipadx=15, ipady=10)
        url_entry.configure(highlightbackground="#BDC3C7", highlightcolor="#4A90E2", highlightthickness=2)

        # Add tooltip
        ToolTip(
            url_entry,
            "支持的平台：YouTube, Bilibili, Vimeo, TED\n"
            "示例：https://www.youtube.com/watch?v=xxx"
        )

    def create_options_section(self, parent):
        """Create options section."""
        options_frame = tk.LabelFrame(
            parent,
            text=" 选项 ",
            font=("Segoe UI", 11, "bold"),
            bg="#ECF0F1",
            fg="#2C3E50",
            relief="flat",
            padx=20,
            pady=15
        )
        options_frame.pack(fill="x", pady=(0, 20))

        # Row 1: Format selection
        row1 = tk.Frame(options_frame, bg="#ECF0F1")
        row1.pack(fill="x", pady=(0, 15))

        # Format selection
        tk.Label(
            row1,
            text="输出格式:",
            font=("Segoe UI", 10),
            bg="#ECF0F1",
            fg="#2C3E50"
        ).pack(side="left", padx=(0, 10))

        format_frame = tk.Frame(row1, bg="#ECF0F1")
        format_frame.pack(side="left")

        formats = [
            ("Obsidian Markdown", "obsidian"),
            ("Notion", "notion"),
            ("JSON", "json"),
        ]

        for i, (text, value) in enumerate(formats):
            tk.Radiobutton(
                format_frame,
                text=text,
                variable=self.format_var,
                value=value,
                font=("Segoe UI", 10),
                bg="#ECF0F1",
                fg="#2C3E50",
                selectcolor="#BDC3C7",
                activebackground="#ECF0F1"
            ).pack(side="left", padx=(0, 15))

        # AI toggle
        ai_check = tk.Checkbutton(
            row1,
            text="使用AI生成学习笔记",
            variable=self.use_ai_var,
            font=("Segoe UI", 10),
            bg="#ECF0F1",
            fg="#2C3E50",
            selectcolor="#BDC3C7",
            activebackground="#ECF0F1"
        )
        ai_check.pack(side="right")
        ToolTip(ai_check, "使用本地Ollama模型\n自动生成结构化学习笔记")

        # Row 2: Model selection
        row2 = tk.Frame(options_frame, bg="#ECF0F1")
        row2.pack(fill="x", pady=(0, 15))

        tk.Label(
            row2,
            text="AI 模型:",
            font=("Segoe UI", 10),
            bg="#ECF0F1",
            fg="#2C3E50"
        ).pack(side="left", padx=(0, 10))

        self.model_combo = ttk.Combobox(
            row2,
            textvariable=self.model_var,
            width=20,
            font=("Segoe UI", 10),
            state="readonly"
        )
        self.model_combo.pack(side="left")
        self.refresh_models()

        # Refresh models button
        refresh_btn = tk.Button(
            row2,
            text="🔄",
            command=self.refresh_models,
            font=("Segoe UI", 10),
            bg="#95A5A6",
            fg="white",
            relief="flat",
            padx=8,
            pady=2,
            cursor="hand2"
        )
        refresh_btn.pack(side="left", padx=(10, 0))
        ToolTip(refresh_btn, "刷新可用模型列表")

        # Row 3: Output directory
        row3 = tk.Frame(options_frame, bg="#ECF0F1")
        row3.pack(fill="x")

        tk.Label(
            row3,
            text="输出目录:",
            font=("Segoe UI", 10),
            bg="#ECF0F1",
            fg="#2C3E50"
        ).pack(side="left", padx=(0, 10))

        dir_entry = tk.Entry(
            row3,
            textvariable=self.output_dir_var,
            font=("Segoe UI", 9),
            relief="flat"
        )
        dir_entry.pack(side="left", fill="x", expand=True, ipadx=10, ipady=5)
        dir_entry.configure(highlightbackground="#BDC3C7", highlightcolor="#4A90E2", highlightthickness=1)

        browse_btn = tk.Button(
            row3,
            text="浏览...",
            command=self.browse_output_dir,
            font=("Segoe UI", 9),
            bg="#95A5A6",
            fg="white",
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2"
        )
        browse_btn.pack(side="left", padx=(10, 0))
        ToolTip(browse_btn, "选择笔记输出目录")

    def browse_output_dir(self):
        """Browse for output directory."""
        from tkinter import filedialog
        directory = filedialog.askdirectory(
            title="选择输出目录",
            initialdir=self.output_dir_var.get()
        )
        if directory:
            self.output_dir_var.set(directory)
            self.set_status(f"输出目录: {directory}")

    def create_buttons_section(self, parent):
        """Create action buttons."""
        buttons_frame = tk.Frame(parent, bg="#ECF0F1")
        buttons_frame.pack(fill="x", pady=(20, 0))

        # Main process button
        StyledButton(
            buttons_frame,
            text="🚀 开始处理",
            command=self.process_video,
            width=620,
            height=55,
            bg_color="#27AE60",
            hover_color="#229954",
            font_size=14
        ).pack(pady=(0, 15))

        # Secondary buttons
        secondary_frame = tk.Frame(buttons_frame, bg="#ECF0F1")
        secondary_frame.pack()

        StyledButton(
            secondary_frame,
            text="📂 打开笔记文件夹",
            command=self.open_notes_folder,
            width=200,
            height=45,
            bg_color="#3498DB",
            hover_color="#2980B9"
        ).pack(side="left", padx=(0, 10))

        StyledButton(
            secondary_frame,
            text="⚙️ 设置",
            command=self.open_settings,
            width=200,
            height=45,
            bg_color="#9B59B6",
            hover_color="#8E44AD"
        ).pack(side="left", padx=(0, 10))

        StyledButton(
            secondary_frame,
            text="❓ 帮助",
            command=self.show_help,
            width=190,
            height=45,
            bg_color="#95A5A6",
            hover_color="#7F8C8D"
        ).pack(side="left")

        # Status bar
        self.status_bar = tk.Label(
            self.root,
            text="就绪",
            font=("Segoe UI", 9),
            bg="#34495E",
            fg="#ECF0F1",
            anchor="w",
            padx=15,
            pady=8
        )
        self.status_bar.pack(side="bottom", fill="x")

    def refresh_models(self):
        """Refresh available AI models."""
        try:
            client = OllamaClient()
            if client.check_connection():
                models = client.list_models()
                self.model_combo['values'] = models
                if models:
                    self.model_var.set(models[0])
                self.set_status(f"找到 {len(models)} 个可用模型")
            else:
                self.model_combo['values'] = []
                self.set_status("Ollama 未运行 - 启动: ollama serve")
        except Exception as e:
            logger.error(f"刷新模型列表失败: {e}")
            self.set_status(f"错误: {str(e)[:40]}")

    def process_video(self):
        """Process the video."""
        url = self.url_var.get().strip()

        if not url:
            messagebox.showwarning("输入要求", "请输入视频链接")
            return

        # Show progress window
        progress = ProgressWindow(self.root, "正在处理视频...")

        # Run processing in thread
        def run_processing():
            try:
                result = asyncio.run(self.do_process(url, progress))
                self.root.after(0, lambda: progress.close())
                self.root.after(0, lambda: messagebox.showinfo(
                    "成功",
                    f"视频处理完成！\n\n{result}"
                ))
                self.root.after(0, lambda: self.set_status("处理完成！"))
            except UnsupportedURLError as e:
                logger.error(f"不支持的 URL: {e}")
                self.root.after(0, lambda: progress.close())
                error_msg = get_error(e.message_key, **e.params)
                self.root.after(0, lambda: messagebox.showerror("错误", error_msg))
            except TranscriptExtractionError as e:
                logger.error(f"字幕提取失败: {e}")
                self.root.after(0, lambda: progress.close())
                error_msg = get_error(e.message_key, **e.params)
                self.root.after(0, lambda: messagebox.showerror("错误", error_msg))
            except OllamaConnectionError as e:
                logger.error(f"Ollama 连接失败: {e}")
                self.root.after(0, lambda: progress.close())
                error_msg = get_error(e.message_key, **e.params)
                self.root.after(0, lambda: messagebox.showerror("错误", error_msg))
            except OllamaModelError as e:
                logger.error(f"Ollama 模型错误: {e}")
                self.root.after(0, lambda: progress.close())
                error_msg = get_error(e.message_key, **e.params)
                self.root.after(0, lambda: messagebox.showerror("错误", error_msg))
            except AIProcessingError as e:
                logger.error(f"AI 处理失败: {e}")
                self.root.after(0, lambda: progress.close())
                error_msg = get_error(e.message_key, **e.params)
                self.root.after(0, lambda: messagebox.showerror("错误", error_msg))
            except NetworkError as e:
                logger.error(f"网络错误: {e}")
                self.root.after(0, lambda: progress.close())
                error_msg = get_error(e.message_key, **e.params)
                self.root.after(0, lambda: messagebox.showerror("错误", error_msg))
            except Exception as error:
                logger.error(f"处理视频失败: {error}", exc_info=True)
                self.root.after(0, lambda: progress.close())
                error_msg = get_error("processing_error", error=str(error))
                self.root.after(0, lambda: messagebox.showerror("错误", error_msg))

        thread = threading.Thread(target=run_processing, daemon=True)
        thread.start()

    async def do_process(self, url: str, progress: ProgressWindow) -> str:
        """Perform the actual processing."""
        result_msg = ""

        # Step 1: Extract video info
        self.root.after(0, lambda: progress.set_step(0))
        factory = ExtractorFactory()
        extractor = factory.get_extractor(url)
        video_info = extractor.get_video_info(url)
        self.root.after(0, lambda: progress.log_message(f"视频: {video_info.title[:50]}..."))

        # Step 2: Extract transcript
        self.root.after(0, lambda: progress.set_step(1))
        transcript = await extractor.extract(url)
        self.root.after(0, lambda: progress.log_message(get_success("transcript_extracted", count=len(transcript.segments))))

        # Step 3: Process with AI
        notes_data = None
        if self.use_ai_var.get():
            self.root.after(0, lambda: progress.set_step(2))
            client = OllamaClient(model=self.model_var.get())
            processor = TranscriptProcessor(client=client)
            notes_data = processor.generate_summary(transcript)
            self.root.after(0, lambda: progress.log_message(get_success("ai_processing_complete")))

        # Step 4: Export
        self.root.after(0, lambda: progress.set_step(3))

        # Get custom output directory
        output_dir = Path(self.output_dir_var.get())
        output_dir.mkdir(parents=True, exist_ok=True)

        # Temporarily override output directory
        from src.utils.config import settings
        original_output_dir = settings.output_dir
        settings.output_dir = str(output_dir)

        try:
            output_format = self.format_var.get()

            if output_format == "notion":
                exporter = NotionExporter()
                result_url = exporter.export(transcript, notes_data)
                result_msg = f"Notion页面已创建:\n{result_url}"
                # Open in browser
                webbrowser.open(result_url)
            elif output_format == "json":
                exporter = JSONExporter()
                output_file = self.output_file_var.get() or None
                output_path = exporter.export(transcript, notes_data, output_file)
                result_msg = f"JSON文件已创建:\n{output_path}"
            else:  # obsidian
                exporter = ObsidianExporter()
                output_file = self.output_file_var.get() or None
                output_path = exporter.export(transcript, notes_data, output_file)
                result_msg = f"笔记已创建:\n{output_path}"
        finally:
            # Restore original output directory
            settings.output_dir = original_output_dir

        # Step 5: Complete
        self.root.after(0, lambda: progress.set_step(4))
        return result_msg

    def open_notes_folder(self):
        """Open the notes folder."""
        output_dir = Path(self.output_dir_var.get())
        if not output_dir.exists():
            output_dir = settings.ensure_output_dir()
        os.startfile(output_dir)

    def open_settings(self):
        """Open settings file."""
        config_file = Path("config.yaml")
        if config_file.exists():
            os.startfile(config_file)
        else:
            messagebox.showinfo("设置", "未找到 config.yaml 文件。\n正在使用默认配置。")

    def show_help(self):
        """Show help dialog."""
        help_text = """
视频转学习笔记工具 - 帮助

支持的平台:
  * YouTube (youtube.com, youtu.be)
  * Bilibili (bilibili.com)
  * Vimeo
  * TED 演讲

输出格式:
  * Obsidian Markdown: 本地 .md 文件，带 YAML 元数据
  * Notion: 直接导出到您的 Notion 数据库

选项说明:
  * 使用 AI: 使用 Ollama 生成本地学习笔记
  * AI 模型: 选择要使用的 AI 模型

使用提示:
  * 中文视频会自动检测语言
  * 处理时间取决于视频长度
  * 笔记保存在 'notes/' 文件夹中

更多信息请查看 README.md
        """
        messagebox.showinfo("帮助", help_text)

    def set_status(self, message: str):
        """Update status bar."""
        if hasattr(self, 'status_bar'):
            self.status_bar.config(text=message)

    def run(self):
        """Run the application."""
        self.root.mainloop()


def main():
    """Main entry point."""
    app = VideoNotesGUI()
    app.run()


if __name__ == "__main__":
    main()
