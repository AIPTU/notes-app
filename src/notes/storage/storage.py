"""
Data persistence layer.
"""

import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import List
from notes.models.note import Note


class Storage:
    """Handles note persistence and backup."""

    def __init__(
        self,
        data_path: str = "data/notes.json",
        auto_backup: bool = True,
        backup_count: int = 5,
    ):
        self.data_path = Path(data_path)
        self.backup_dir = self.data_path.parent / "backups"
        self.auto_backup = auto_backup
        self.backup_count = backup_count
        self._init_storage()

    def _init_storage(self):
        """Initialize storage directories."""
        self.data_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.data_path.exists():
            self.save_notes([])

    def save_notes(self, notes: List[Note]):
        """Save notes to file with optional backup."""
        if self.auto_backup and self.data_path.exists():
            self._create_backup()

        data = [n.to_dict() for n in notes]
        temp_path = self.data_path.with_suffix(".tmp")

        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        temp_path.replace(self.data_path)

    def _create_backup(self):
        """Create automatic backup."""
        self.backup_dir.mkdir(exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = self.backup_dir / f"backup_{ts}.json"

        shutil.copy2(self.data_path, backup_file)

        # Clean old backups
        backups = sorted(self.backup_dir.glob("backup_*.json"), reverse=True)
        for old in backups[self.backup_count :]:
            old.unlink()

    def load_notes(self) -> List[Note]:
        """Load notes from file."""
        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                return [Note.from_dict(d) for d in json.load(f)]
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def export_to_file(self, notes: List[Note], path: str, format_type: str = "json"):
        """Export notes to external file."""
        export_path = Path(path)
        export_path.parent.mkdir(parents=True, exist_ok=True)

        if format_type == "json":
            with open(export_path, "w", encoding="utf-8") as f:
                json.dump([n.to_dict() for n in notes], f, indent=2, ensure_ascii=False)
        else:
            with open(export_path, "w", encoding="utf-8") as f:
                for note in notes:
                    f.write(f"{'='*70}\n")
                    f.write(f"Title: {note.title}\n")
                    f.write(f"Priority: {note.priority.value}\n")
                    f.write(f"Tags: {', '.join(note.tags) if note.tags else 'None'}\n")
                    f.write(f"Created: {note.created_at}\n")
                    f.write(f"Modified: {note.modified_at}\n")
                    f.write(f"{'-'*70}\n")
                    f.write(f"{note.content}\n\n")

    def import_from_file(self, path: str) -> List[Note]:
        """Import notes from external file."""
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return [Note.from_dict(d) for d in data]

    def get_storage_stats(self) -> dict:
        """Get storage statistics."""
        file_size = self.data_path.stat().st_size if self.data_path.exists() else 0

        backup_files = (
            list(self.backup_dir.glob("backup_*.json"))
            if self.backup_dir.exists()
            else []
        )
        backup_count = len(backup_files)
        total_backup_size = sum(f.stat().st_size for f in backup_files)

        return {
            "file_size": file_size,
            "backup_count": backup_count,
            "total_backup_size": total_backup_size,
        }
