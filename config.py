"""
Configuration management for the notes application.

Handles loading, saving, and validating user preferences.
"""

import json
import os
from typing import Any, Dict


class Config:
    """
    Manages application configuration with defaults and validation.
    """

    DEFAULT_CONFIG = {
        "default_priority": "medium",
        "date_format": "%Y-%m-%d %H:%M:%S",
        "auto_backup": True,
        "backup_count": 5,
        "search_case_sensitive": False,
        "editor_word_wrap": True,
        "default_tags": [],
        "sort_order": "modified_desc",  # modified_desc, created_desc, title_asc
    }

    def __init__(self, config_path: str = "data/config.json"):
        """
        Initialize configuration manager.

        Args:
            config_path: Path to configuration file
        """
        self.config_path = config_path
        self.settings = self.DEFAULT_CONFIG.copy()
        self._ensure_config_exists()
        self.load()

    def _ensure_config_exists(self):
        """Create default config file if it doesn't exist."""
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        if not os.path.exists(self.config_path):
            self.save()

    def load(self):
        """
        Load configuration from file.
        Merges with defaults to handle new settings.
        """
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                loaded_config = json.load(f)
                # Merge with defaults (preserves new default keys)
                self.settings.update(loaded_config)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Warning: Could not load config ({e}). Using defaults.")
            self.settings = self.DEFAULT_CONFIG.copy()

    def save(self):
        """Save current configuration to file."""
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Error: Could not save config ({e})")

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value.

        Args:
            key: Configuration key
            default: Default value if key not found

        Returns:
            Configuration value
        """
        return self.settings.get(key, default)

    def set(self, key: str, value: Any):
        """
        Set a configuration value and save.

        Args:
            key: Configuration key
            value: New value
        """
        self.settings[key] = value
        self.save()

    def reset_to_defaults(self):
        """Reset all settings to defaults."""
        self.settings = self.DEFAULT_CONFIG.copy()
        self.save()

    def display(self) -> str:
        """
        Get formatted string of all settings.

        Returns:
            Formatted configuration string
        """
        lines = ["Current Configuration:", "=" * 40]
        for key, value in self.settings.items():
            lines.append(f"  {key}: {value}")
        return "\n".join(lines)

    def __getitem__(self, key: str) -> Any:
        """Allow dictionary-style access."""
        return self.settings[key]

    def __setitem__(self, key: str, value: Any):
        """Allow dictionary-style setting."""
        self.set(key, value)
