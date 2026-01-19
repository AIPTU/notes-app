"""
Import and export functionality.
"""

from typing import List, Tuple
from datetime import datetime
from pathlib import Path
from notes.models.note import Note
from notes.storage.storage import Storage


class ImportExport:
    """Handles importing and exporting notes."""

    def __init__(self, storage: Storage):
        self.storage = storage

    def export_notes(
        self, notes: List[Note], export_path: str, format_type: str = "json"
    ) -> bool:
        """Export notes to a file."""
        try:
            self.storage.export_to_file(notes, export_path, format_type)
            return True
        except IOError as e:
            print(f"Failed to export notes: {e}")
            return False

    def import_notes(self, import_path: str, merge: bool = True) -> Tuple[int, int]:
        """Import notes from a file."""
        try:
            imported_notes = self.storage.import_from_file(import_path)
            imported_count = len(imported_notes)

            if merge:
                existing_notes = self.storage.load_notes()
                all_notes = existing_notes + imported_notes
                self.storage.save_notes(all_notes)
            else:
                self.storage.save_notes(imported_notes)

            return imported_count, 0
        except IOError as e:
            print(f"Failed to import notes: {e}")
            return 0, 0

    def export_by_tag(
        self, notes: List[Note], tag: str, export_path: str, format_type: str = "json"
    ) -> int:
        """Export notes with a specific tag."""
        tag_normalized = tag.strip().lower()
        filtered_notes = [note for note in notes if tag_normalized in note.tags]

        if filtered_notes:
            self.export_notes(filtered_notes, export_path, format_type)

        return len(filtered_notes)

    def export_by_priority(
        self,
        notes: List[Note],
        priority: str,
        export_path: str,
        format_type: str = "json",
    ) -> int:
        """Export notes with a specific priority."""
        filtered_notes = [note for note in notes if note.priority.value == priority]

        if filtered_notes:
            self.export_notes(filtered_notes, export_path, format_type)

        return len(filtered_notes)

    def create_backup(self, notes: List[Note], backup_name: str = None) -> str:
        """Create a manual backup."""
        if backup_name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"manual_backup_{timestamp}.json"

        backup_dir = Path(self.storage.data_path).parent / "backups"
        backup_dir.mkdir(exist_ok=True)

        backup_path = backup_dir / backup_name
        self.export_notes(notes, str(backup_path), "json")

        return str(backup_path)

    def restore_from_backup(self, backup_path: str) -> int:
        """Restore notes from a backup."""
        imported_count, _ = self.import_notes(backup_path, merge=False)
        return imported_count
