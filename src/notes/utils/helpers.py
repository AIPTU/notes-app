"""
Utility functions and helpers.
"""

import os
from datetime import datetime
from typing import List, Optional


def format_timestamp(dt: datetime, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """Format datetime to string."""
    return dt.strftime(format_str)


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def truncate_text(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """Truncate text to maximum length."""
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def validate_priority(priority: str) -> bool:
    """Validate priority string."""
    return priority in ["low", "medium", "high", "none"]


def parse_tags_input(tag_string: str) -> List[str]:
    """Parse comma-separated tags string."""
    if not tag_string.strip():
        return []
    return [tag.strip() for tag in tag_string.split(",") if tag.strip()]


def format_tags_list(tags: List[str]) -> str:
    """Format tags list to string."""
    return ", ".join(tags) if tags else "No tags"


def clear_screen():
    """Clear the terminal screen."""
    os.system("cls" if os.name == "nt" else "clear")
