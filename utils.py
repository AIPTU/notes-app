import os
from datetime import datetime
from typing import List, Optional


def format_timestamp(dt: datetime, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    return dt.strftime(format_str)


def format_file_size(size_bytes: int) -> str:
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def truncate_text(text: str, max_length: int = 50, suffix: str = "...") -> str:
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def validate_priority(priority: str) -> bool:
    return priority in ["low", "medium", "high", "none"]


def parse_tags_input(tag_string: str) -> List[str]:
    if not tag_string.strip():
        return []
    return [tag.strip() for tag in tag_string.split(",") if tag.strip()]


def format_tags_list(tags: List[str]) -> str:
    return ", ".join(tags) if tags else "Tidak ada tag"


def get_user_input(
    prompt: str, default: Optional[str] = None, allow_empty: bool = False
) -> str:
    display_prompt = f"{prompt} [{default}]: " if default else f"{prompt}: "

    while True:
        user_input = input(display_prompt).strip()

        if not user_input and default:
            return default

        if not user_input and not allow_empty:
            print("Input tidak boleh kosong. Silakan coba lagi.")
            continue

        return user_input


def get_user_confirmation(prompt: str, default: bool = False) -> bool:
    default_str = "Y/n" if default else "y/N"
    user_input = input(f"{prompt} ({default_str}): ").strip().lower()

    if not user_input:
        return default

    return user_input in ["y", "yes", "ya"]


def get_multiline_input(prompt: str) -> str:
    print(f"{prompt} (tekan Enter 2x untuk selesai):")
    lines = []
    empty_line_count = 0

    while True:
        line = input()
        if not line:
            empty_line_count += 1
            if empty_line_count >= 2:
                break
        else:
            lines.extend([""] * empty_line_count)
            empty_line_count = 0
            lines.append(line)

    return "\n".join(lines)


def display_note_list(
    notes: List, numbered: bool = True, show_content_preview: bool = False
):
    if not notes:
        print("Tidak ada catatan.")
        return

    for i, item in enumerate(notes, 1):
        if isinstance(item, tuple):
            note, score = item
            score_str = f" [Skor: {score}]" if score > 0 else ""
        else:
            note = item
            score_str = ""

        prefix = f"{i}. " if numbered else "• "
        print(f"\n{prefix}{note.title}{score_str}")
        print(f"   ID: {note.id[:8]}... | Prioritas: {note.priority.value.upper()}")
        print(f"   Tag: {format_tags_list(note.tags)}")
        print(f"   Diubah: {format_timestamp(note.modified_at, '%Y-%m-%d %H:%M')}")

        if show_content_preview and note.content:
            preview = truncate_text(note.content, 100)
            print(f"   Preview: {preview}")


def display_note_detail(note):
    print("\n" + "=" * 70)
    print(f"JUDUL: {note.title}")
    print("=" * 70)
    print(f"ID: {note.id}")
    print(f"Prioritas: {note.priority.value.upper()}")
    print(f"Tag: {format_tags_list(note.tags)}")
    print(f"Jumlah Kata: {note.word_count}")
    print(f"Dibuat: {format_timestamp(note.created_at)}")
    print(f"Diubah: {format_timestamp(note.modified_at)}")
    print("-" * 70)
    print(note.content if note.content else "(Tidak ada konten)")
    print("=" * 70)


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_header(text: str):
    print("\n" + "=" * 70)
    print(text.center(70))
    print("=" * 70)


def print_section(text: str):
    print(f"\n{text}")
    print("-" * len(text))
