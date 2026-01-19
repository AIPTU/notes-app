"""
UI theme and styling constants.
"""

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


def get_fonts():
    """Get font configuration with fallbacks."""
    try:
        return {
            "title": ("SF Pro Display", 24, "bold"),
            "heading": ("SF Pro Display", 14, "bold"),
            "body": ("SF Pro Text", 11),
            "small": ("SF Pro Text", 9),
        }
    except (OSError, RuntimeError):
        return {
            "title": ("Arial", 24, "bold"),
            "heading": ("Arial", 14, "bold"),
            "body": ("Arial", 11),
            "small": ("Arial", 9),
        }
