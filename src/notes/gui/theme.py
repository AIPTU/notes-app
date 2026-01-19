"""
UI theme and styling constants.
"""

import os

COLORS = {
    "bg_primary": "#0f172a",
    "bg_secondary": "#1e293b",
    "bg_tertiary": "#334155",
    "bg_card": "#1e293b",
    "bg_input": "#0f172a",
    "accent": "#6366f1",
    "accent_hover": "#4f46e5",
    "text_primary": "#f8fafc",
    "text_secondary": "#94a3b8",
    "text_muted": "#64748b",
    "border": "#334155",
    "success": "#22c55e",
    "warning": "#f59e0b",
    "danger": "#ef4444",
    "high": "#ef4444",
    "medium": "#f59e0b",
    "low": "#22c55e",
    "none": "#64748b",
}


def get_fonts(config=None):
    """Get font configuration with fallbacks and environment-based sizing."""
    # Get base font size from config or environment
    if config:
        base_size = config.get("editor_font_size", 12)
    else:
        try:
            base_size = int(os.getenv("EDITOR_FONT_SIZE", "12"))
        except ValueError:
            base_size = 12

    # Calculate relative sizes based on base font size
    title_size = base_size * 2  # 24 when base is 12
    heading_size = max(base_size + 2, int(base_size * 1.17))  # 14 when base is 12
    small_size = max(base_size - 3, int(base_size * 0.75))  # 9 when base is 12

    try:
        return {
            "title": ("SF Pro Display", title_size, "bold"),
            "heading": ("SF Pro Display", heading_size, "bold"),
            "body": ("SF Pro Text", base_size),
            "small": ("SF Pro Text", small_size),
        }
    except (OSError, RuntimeError):
        return {
            "title": ("Arial", title_size, "bold"),
            "heading": ("Arial", heading_size, "bold"),
            "body": ("Arial", base_size),
            "small": ("Arial", small_size),
        }
