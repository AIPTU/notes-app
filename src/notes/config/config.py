"""
Application configuration management.
"""

import json
import os
from typing import Any


def _get_bool_env(key: str, default: bool) -> bool:
    """Get boolean environment variable."""
    value = os.getenv(key)
    if value is None:
        return default
    return value.lower() in ("true", "1", "yes", "on")


def _get_int_env(key: str, default: int) -> int:
    """Get integer environment variable."""
    value = os.getenv(key)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _get_list_env(key: str, default: list) -> list:
    """Get list environment variable (comma-separated)."""
    value = os.getenv(key)
    if value is None or not value.strip():
        return default
    return [item.strip() for item in value.split(",") if item.strip()]


class Config:
    """Manages application configuration with environment variable support."""

    DEFAULT_CONFIG = {
        "app_name": "Notes",
        "app_version": "1.0.0",
        "window_width": 1400,
        "window_height": 800,
        "window_min_width": 1200,
        "window_min_height": 700,
        "data_dir": "data",
        "notes_file": "notes.json",
        "config_file": "config.json",
        "default_priority": "medium",
        "default_note_title": "Untitled",
        "date_format": "%Y-%m-%d %H:%M:%S",
        "auto_backup": True,
        "backup_count": 5,
        "backup_interval": 300,
        "search_case_sensitive": False,
        "search_min_query_length": 2,
        "editor_word_wrap": True,
        "editor_font_size": 12,
        "editor_auto_save": False,
        "editor_auto_save_interval": 30,
        "theme": "dark",
        "accent_color": "#6366f1",
        "default_tags": [],
        "sort_order": "modified_desc",
        "max_notes_display": 1000,
        "enable_search_highlighting": True,
        "log_level": "INFO",
        "log_file": "logs/app.log",
        "enable_file_logging": False,
        "debug_mode": False,
        "show_word_count": True,
        "enable_statistics": True,
    }

    def __init__(self, config_path: str = None):
        # Use environment variable for config path if not provided
        if config_path is None:
            data_dir = os.getenv("DATA_DIR", "data")
            config_file = os.getenv("CONFIG_FILE", "config.json")
            config_path = os.path.join(data_dir, config_file)

        self.config_path = config_path
        self.settings = self._load_from_env()
        self._ensure_config_exists()
        self._merge_from_file()

    def _load_from_env(self) -> dict:
        """Load configuration from environment variables."""
        config = self.DEFAULT_CONFIG.copy()

        # Application settings
        config["app_name"] = os.getenv("APP_NAME", config["app_name"])
        config["app_version"] = os.getenv("APP_VERSION", config["app_version"])

        # Window settings
        config["window_width"] = _get_int_env("WINDOW_WIDTH", config["window_width"])
        config["window_height"] = _get_int_env("WINDOW_HEIGHT", config["window_height"])
        config["window_min_width"] = _get_int_env(
            "WINDOW_MIN_WIDTH", config["window_min_width"]
        )
        config["window_min_height"] = _get_int_env(
            "WINDOW_MIN_HEIGHT", config["window_min_height"]
        )

        # Data directory
        config["data_dir"] = os.getenv("DATA_DIR", config["data_dir"])
        config["notes_file"] = os.getenv("NOTES_FILE", config["notes_file"])
        config["config_file"] = os.getenv("CONFIG_FILE", config["config_file"])

        # Backup settings
        config["auto_backup"] = _get_bool_env("AUTO_BACKUP", config["auto_backup"])
        config["backup_count"] = _get_int_env("BACKUP_COUNT", config["backup_count"])
        config["backup_interval"] = _get_int_env(
            "BACKUP_INTERVAL", config["backup_interval"]
        )

        # Search settings
        config["search_case_sensitive"] = _get_bool_env(
            "SEARCH_CASE_SENSITIVE", config["search_case_sensitive"]
        )
        config["search_min_query_length"] = _get_int_env(
            "SEARCH_MIN_QUERY_LENGTH", config["search_min_query_length"]
        )

        # Editor settings
        config["editor_word_wrap"] = _get_bool_env(
            "EDITOR_WORD_WRAP", config["editor_word_wrap"]
        )
        config["editor_font_size"] = _get_int_env(
            "EDITOR_FONT_SIZE", config["editor_font_size"]
        )
        config["editor_auto_save"] = _get_bool_env(
            "EDITOR_AUTO_SAVE", config["editor_auto_save"]
        )
        config["editor_auto_save_interval"] = _get_int_env(
            "EDITOR_AUTO_SAVE_INTERVAL", config["editor_auto_save_interval"]
        )

        # UI theme
        config["theme"] = os.getenv("THEME", config["theme"])
        config["accent_color"] = os.getenv("ACCENT_COLOR", config["accent_color"])

        # Default note settings
        config["default_priority"] = os.getenv(
            "DEFAULT_PRIORITY", config["default_priority"]
        )
        config["default_note_title"] = os.getenv(
            "DEFAULT_NOTE_TITLE", config["default_note_title"]
        )
        config["default_tags"] = _get_list_env("DEFAULT_TAGS", config["default_tags"])

        # Performance
        config["max_notes_display"] = _get_int_env(
            "MAX_NOTES_DISPLAY", config["max_notes_display"]
        )
        config["enable_search_highlighting"] = _get_bool_env(
            "ENABLE_SEARCH_HIGHLIGHTING", config["enable_search_highlighting"]
        )

        # Logging
        config["log_level"] = os.getenv("LOG_LEVEL", config["log_level"])
        config["log_file"] = os.getenv("LOG_FILE", config["log_file"])
        config["enable_file_logging"] = _get_bool_env(
            "ENABLE_FILE_LOGGING", config["enable_file_logging"]
        )

        # Development
        config["debug_mode"] = _get_bool_env("DEBUG_MODE", config["debug_mode"])
        config["show_word_count"] = _get_bool_env(
            "SHOW_WORD_COUNT", config["show_word_count"]
        )
        config["enable_statistics"] = _get_bool_env(
            "ENABLE_STATISTICS", config["enable_statistics"]
        )

        return config

    def _ensure_config_exists(self):
        """Ensure config directory and file exist."""
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        if not os.path.exists(self.config_path):
            self.save()

    def _merge_from_file(self):
        """Merge configuration from file (file values override defaults but not env vars)."""
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                loaded_config = json.load(f)
                # Only update settings that weren't set by environment variables
                for key, value in loaded_config.items():
                    if key in self.settings and os.getenv(key.upper()) is None:
                        self.settings[key] = value
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(
                f"Warning: Could not load config file ({e}). Using environment/defaults."
            )

    def load(self):
        """Reload configuration from environment and file."""
        self.settings = self._load_from_env()
        self._merge_from_file()

    def save(self):
        """Save configuration to file."""
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Failed to save config: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        return self.settings.get(key, default)

    def set(self, key: str, value: Any):
        """Set configuration value."""
        self.settings[key] = value
        self.save()

    def reset_to_defaults(self):
        """Reset to default configuration."""
        self.settings = self.DEFAULT_CONFIG.copy()
        self.save()

    def display(self) -> str:
        """Get formatted configuration display."""
        lines = ["Current Configuration:", "=" * 40]
        for key, value in self.settings.items():
            lines.append(f"  {key}: {value}")
        return "\n".join(lines)

    def __getitem__(self, key: str) -> Any:
        """Dictionary-style access."""
        return self.settings[key]

    def __setitem__(self, key: str, value: Any):
        """Dictionary-style setting."""
        self.set(key, value)
