import json
import os
from typing import Any, Dict


class Config:
    DEFAULT_CONFIG = {
        "default_priority": "medium",
        "date_format": "%Y-%m-%d %H:%M:%S",
        "auto_backup": True,
        "backup_count": 5,
        "search_case_sensitive": False,
        "editor_word_wrap": True,
        "default_tags": [],
        "sort_order": "modified_desc",
    }

    def __init__(self, config_path: str = "data/config.json"):
        self.config_path = config_path
        self.settings = self.DEFAULT_CONFIG.copy()
        self._ensure_config_exists()
        self.load()

    def _ensure_config_exists(self):
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        if not os.path.exists(self.config_path):
            self.save()

    def load(self):
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                loaded_config = json.load(f)
                self.settings.update(loaded_config)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(
                f"Peringatan: Tidak dapat memuat konfigurasi ({e}). Menggunakan default."
            )
            self.settings = self.DEFAULT_CONFIG.copy()

    def save(self):
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Gagal menyimpan konfigurasi: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        return self.settings.get(key, default)

    def set(self, key: str, value: Any):
        self.settings[key] = value
        self.save()

    def reset_to_defaults(self):
        self.settings = self.DEFAULT_CONFIG.copy()
        self.save()

    def display(self) -> str:
        lines = ["Konfigurasi Saat Ini:", "=" * 40]
        for key, value in self.settings.items():
            lines.append(f"  {key}: {value}")
        return "\n".join(lines)

    def __getitem__(self, key: str) -> Any:
        return self.settings[key]

    def __setitem__(self, key: str, value: Any):
        self.set(key, value)
