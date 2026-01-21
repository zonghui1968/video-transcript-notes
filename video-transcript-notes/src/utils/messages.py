"""Chinese error messages for better user experience."""

# Error messages in Chinese
ERROR_MESSAGES = {
    "ollama_not_running": "Ollama 未运行。请启动 Ollama 服务：ollama serve",
    "ollama_connection_failed": "无法连接到 Ollama。请检查 Ollama 是否正在运行",
    "model_not_found": "模型 '{model}' 未找到。可用模型：{models}",
    "no_subtitles": "该视频没有可用的字幕",
    "unsupported_url": "不支持的视频 URL。支持的格式：YouTube, Bilibili, Vimeo, TED",
    "transcript_extraction_failed": "字幕提取失败：{error}",
    "ai_processing_failed": "AI 处理失败：{error}",
    "file_creation_failed": "文件创建失败：{error}",
    "notion_api_error": "Notion API 错误：请检查 API key 和数据库 ID",
    "network_error": "网络错误：{error}",
    "invalid_url": "无效的 URL 格式",
    "processing_error": "处理出错：{error}",
}

SUCCESS_MESSAGES = {
    "transcript_extracted": "成功提取 {count} 条字幕片段",
    "ai_processing_complete": "AI 处理完成",
    "note_created": "笔记已创建：{path}",
    "notion_page_created": "Notion 页面已创建：{url}",
    "processing_complete": "处理完成！",
    "video_info_extracted": "成功获取视频信息",
}


def get_error(key: str, **kwargs) -> str:
    """Get formatted error message.

    Args:
        key: Error message key
        **kwargs: Format parameters

    Returns:
        Formatted error message
    """
    return ERROR_MESSAGES.get(key, f"错误：{key}").format(**kwargs)


def get_success(key: str, **kwargs) -> str:
    """Get formatted success message.

    Args:
        key: Success message key
        **kwargs: Format parameters

    Returns:
        Formatted success message
    """
    return SUCCESS_MESSAGES.get(key, "操作成功").format(**kwargs)
