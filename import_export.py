"""
Import and export functionality for notes.

Handles bulk operations and data portability.
"""

from typing import List
from models import Note
from storage import Storage


class ImportExport:
    """
    Manages importing and exporting notes in various formats.
    """

    def __init__(self, storage: Storage):
        """
        Initialize import/export manager.

        Args:
            storage: Storage instance for file operations
        """
        self.storage = storage

    def export_notes(
        self, notes: List[Note], export_path: str, format_type: str = "json"
    ) -> bool:
        """
        Export notes to a file.

        Args:
            notes: List of notes to export
            export_path: Destination file path
            format_type: Export format ("json" or "txt")

        Returns:
            True if successful, False otherwise
        """
        try:
            self.storage.export_to_file(notes, export_path, format_type)
            return True
        except Exception as e:
            print(f"Error exporting notes: {e}")
            return False

    def import_notes(self, import_path: str, merge: bool = True) -> Tuple[int, int]:
        """
        Import notes from a JSON file.

        Args:
            import_path: Path to import file
            merge: If True, merge with existing notes; if False, replace all notes

        Returns:
            Tuple of (imported_count, skipped_count)
        """
        try:
            imported_notes = self.storage.import_from_file(import_path)
            imported_count = len(imported_notes)
            skipped_count = 0

            if merge:
                # Merge: add imported notes to existing collection
                existing_notes = self.storage.load_notes()
                all_notes = existing_notes + imported_notes
                self.storage.save_notes(all_notes)
            else:
                # Replace: overwrite existing notes
                self.storage.save_notes(imported_notes)

            return imported_count, skipped_count
        except Exception as e:
            print(f"Error importing notes: {e}")
            return 0, 0

    def export_by_tag(
        self, notes: List[Note], tag: str, export_path: str, format_type: str = "json"
    ) -> int:
        """
        Export only notes with a specific tag.

        Args:
            notes: All notes
            tag: Tag to filter by
            export_path: Destination file path
            format_type: Export format

        Returns:
            Number of notes exported
        """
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
        """
        Export only notes with a specific priority.

        Args:
            notes: All notes
            priority: Priority level to filter by
            export_path: Destination file path
            format_type: Export format

        Returns:
            Number of notes exported
        """
        filtered_notes = [note for note in notes if note.priority == priority]

        if filtered_notes:
            self.export_notes(filtered_notes, export_path, format_type)

        return len(filtered_notes)

    def create_backup(self, notes: List[Note], backup_name: str = None) -> str:
        """
        Create a manual backup of all notes.

        Args:
            notes: Notes to backup
            backup_name: Optional custom backup name

        Returns:
            Path to backup file
        """
        from datetime import datetime
        import os

        if backup_name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"manual_backup_{timestamp}.json"

        backup_dir = os.path.join(os.path.dirname(self.storage.data_path), "backups")
        os.makedirs(backup_dir, exist_ok=True)

        backup_path = os.path.join(backup_dir, backup_name)
        self.export_notes(notes, backup_path, "json")

        return backup_path

    def restore_from_backup(self, backup_path: str) -> int:
        """
        Restore notes from a backup file.

        Args:
            backup_path: Path to backup file

        Returns:
            Number of notes restored
        """
        imported_count, _ = self.import_notes(backup_path, merge=False)
        return imported_count


# Fix import
from typing import Tuple
