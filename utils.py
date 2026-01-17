"""
Utility functions for the notes application.

Helper functions for formatting, validation, and user input.
"""

from datetime import datetime
from typing import List, Optional


def format_timestamp(dt: datetime, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Format a datetime object as a string.

    Args:
        dt: Datetime object to format
        format_str: Format string

    Returns:
        Formatted datetime string
    """
    return dt.strftime(format_str)


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.

    Args:
        size_bytes: Size in bytes

    Returns:
        Formatted size string (e.g., "1.5 MB")
    """
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def truncate_text(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """
    Truncate text to specified length.

    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated

    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def validate_priority(priority: str) -> bool:
    """
    Check if priority value is valid.

    Args:
        priority: Priority string to validate

    Returns:
        True if valid, False otherwise
    """
    return priority in ["low", "medium", "high", "none"]


def parse_tags_input(tag_string: str) -> List[str]:
    """
    Parse a comma-separated string of tags into a list.

    Args:
        tag_string: Comma-separated tags

    Returns:
        List of parsed tags
    """
    if not tag_string.strip():
        return []

    tags = [tag.strip() for tag in tag_string.split(",")]
    return [tag for tag in tags if tag]  # Remove empty strings


def format_tags_list(tags: List[str]) -> str:
    """
    Format a list of tags as a comma-separated string.

    Args:
        tags: List of tags

    Returns:
        Comma-separated string
    """
    return ", ".join(tags) if tags else "No tags"


def get_user_input(
    prompt: str, default: Optional[str] = None, allow_empty: bool = False
) -> str:
    """
    Get input from user with validation.

    Args:
        prompt: Prompt message
        default: Default value if user provides no input
        allow_empty: Whether to allow empty input

    Returns:
        User input string
    """
    if default:
        prompt = f"{prompt} [{default}]: "
    else:
        prompt = f"{prompt}: "

    while True:
        user_input = input(prompt).strip()

        if not user_input and default:
            return default

        if not user_input and not allow_empty:
            print("Input cannot be empty. Please try again.")
            continue

        return user_input


def get_user_confirmation(prompt: str, default: bool = False) -> bool:
    """
    Get yes/no confirmation from user.

    Args:
        prompt: Prompt message
        default: Default value if user just presses Enter

    Returns:
        True for yes, False for no
    """
    default_str = "Y/n" if default else "y/N"
    user_input = input(f"{prompt} ({default_str}): ").strip().lower()

    if not user_input:
        return default

    return user_input in ["y", "yes"]


def get_multiline_input(prompt: str) -> str:
    """
    Get multiline input from user.
    User can end input by entering an empty line.

    Args:
        prompt: Prompt message

    Returns:
        Multiline input as a single string
    """
    print(f"{prompt} (press Enter twice to finish):")
    lines = []
    empty_line_count = 0

    while True:
        line = input()
        if not line:
            empty_line_count += 1
            if empty_line_count >= 2:
                break
        else:
            # Add any pending empty lines
            lines.extend([""] * empty_line_count)
            empty_line_count = 0
            lines.append(line)

    return "\n".join(lines)


def display_note_list(
    notes: List, numbered: bool = True, show_content_preview: bool = False
):
    """
    Display a formatted list of notes.

    Args:
        notes: List of Note objects or (Note, score) tuples
        numbered: Whether to show numbers
        show_content_preview: Whether to show content preview
    """
    if not notes:
        print("No notes found.")
        return

    for i, item in enumerate(notes, 1):
        # Handle both Note objects and (Note, score) tuples
        if isinstance(item, tuple):
            note, score = item
            score_str = f" [Score: {score}]" if score > 0 else ""
        else:
            note = item
            score_str = ""

        prefix = f"{i}. " if numbered else "• "
        print(f"\n{prefix}{note.title}{score_str}")
        print(f"   ID: {note.id[:8]}... | Priority: {note.priority.upper()}")
        print(f"   Tags: {format_tags_list(note.tags)}")
        print(f"   Modified: {format_timestamp(note.modified_at, '%Y-%m-%d %H:%M')}")

        if show_content_preview and note.content:
            preview = truncate_text(note.content, 100)
            print(f"   Preview: {preview}")


def display_note_detail(note):
    """
    Display detailed view of a single note.

    Args:
        note: Note object to display
    """
    print("\n" + "=" * 70)
    print(f"TITLE: {note.title}")
    print("=" * 70)
    print(f"ID: {note.id}")
    print(f"Priority: {note.priority.upper()}")
    print(f"Tags: {format_tags_list(note.tags)}")
    print(f"Word Count: {note.word_count}")
    print(f"Created: {format_timestamp(note.created_at)}")
    print(f"Modified: {format_timestamp(note.modified_at)}")
    print("-" * 70)
    print(note.content if note.content else "(No content)")
    print("=" * 70)


def clear_screen():
    """Clear the terminal screen."""
    import os

    os.system("cls" if os.name == "nt" else "clear")


def print_header(text: str):
    """
    Print a formatted header.

    Args:
        text: Header text
    """
    print("\n" + "=" * 70)
    print(text.center(70))
    print("=" * 70)


def print_section(text: str):
    """
    Print a formatted section title.

    Args:
        text: Section text
    """
    print(f"\n{text}")
    print("-" * len(text))
