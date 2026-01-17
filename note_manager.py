"""
Core business logic for note management.

Handles CRUD operations, tag management, and note retrieval.
"""

from typing import List, Optional
from models import Note
from storage import Storage


class NoteManager:
    """
    Manages all note operations with persistent storage.
    """

    def __init__(self, storage: Storage):
        """
        Initialize the note manager.

        Args:
            storage: Storage instance for persistence
        """
        self.storage = storage
        self.notes: List[Note] = []
        self.load_notes()

    def load_notes(self):
        """Load all notes from storage."""
        try:
            self.notes = self.storage.load_notes()
        except IOError as e:
            print(f"Error loading notes: {e}")
            self.notes = []

    def save_notes(self):
        """Save all notes to storage."""
        try:
            self.storage.save_notes(self.notes)
        except IOError as e:
            print(f"Error saving notes: {e}")

    def create_note(
        self,
        title: str,
        content: str = "",
        tags: Optional[List[str]] = None,
        priority: str = "none",
    ) -> Note:
        """
        Create a new note.

        Args:
            title: Note title
            content: Note content (default empty)
            tags: List of tags (default empty)
            priority: Priority level (default "none")

        Returns:
            Created Note object
        """
        if not title.strip():
            raise ValueError("Note title cannot be empty")

        note = Note(title=title, content=content, tags=tags, priority=priority)
        self.notes.append(note)
        self.save_notes()
        return note

    def get_note_by_id(self, note_id: str) -> Optional[Note]:
        """
        Retrieve a note by its ID.

        Args:
            note_id: UUID of the note

        Returns:
            Note object or None if not found
        """
        for note in self.notes:
            if note.id == note_id:
                return note
        return None

    def get_all_notes(self, sort_by: str = "modified_desc") -> List[Note]:
        """
        Get all notes, optionally sorted.

        Args:
            sort_by: Sort order (modified_desc, created_desc, title_asc, priority)

        Returns:
            List of Note objects
        """
        if sort_by == "modified_desc":
            return sorted(self.notes, key=lambda n: n.modified_at, reverse=True)
        elif sort_by == "created_desc":
            return sorted(self.notes, key=lambda n: n.created_at, reverse=True)
        elif sort_by == "title_asc":
            return sorted(self.notes, key=lambda n: n.title.lower())
        elif sort_by == "priority":
            priority_order = {"high": 0, "medium": 1, "low": 2, "none": 3}
            return sorted(self.notes, key=lambda n: priority_order.get(n.priority, 3))
        else:
            return self.notes.copy()

    def update_note(
        self,
        note_id: str,
        title: Optional[str] = None,
        content: Optional[str] = None,
        tags: Optional[List[str]] = None,
        priority: Optional[str] = None,
    ) -> bool:
        """
        Update an existing note.

        Args:
            note_id: UUID of note to update
            title: New title (if provided)
            content: New content (if provided)
            tags: New tags (if provided)
            priority: New priority (if provided)

        Returns:
            True if updated, False if note not found
        """
        note = self.get_note_by_id(note_id)
        if not note:
            return False

        note.update(title=title, content=content, tags=tags, priority=priority)
        self.save_notes()
        return True

    def delete_note(self, note_id: str) -> bool:
        """
        Delete a note by ID.

        Args:
            note_id: UUID of note to delete

        Returns:
            True if deleted, False if not found
        """
        note = self.get_note_by_id(note_id)
        if not note:
            return False

        self.notes.remove(note)
        self.save_notes()
        return True

    def add_tags_to_note(self, note_id: str, tags: List[str]) -> bool:
        """
        Add tags to an existing note.

        Args:
            note_id: UUID of note
            tags: Tags to add

        Returns:
            True if successful, False if note not found
        """
        note = self.get_note_by_id(note_id)
        if not note:
            return False

        note.add_tags(tags)
        self.save_notes()
        return True

    def remove_tags_from_note(self, note_id: str, tags: List[str]) -> bool:
        """
        Remove tags from an existing note.

        Args:
            note_id: UUID of note
            tags: Tags to remove

        Returns:
            True if successful, False if note not found
        """
        note = self.get_note_by_id(note_id)
        if not note:
            return False

        note.remove_tags(tags)
        self.save_notes()
        return True

    def get_all_tags(self) -> List[str]:
        """
        Get all unique tags across all notes, sorted alphabetically.

        Returns:
            Sorted list of unique tags
        """
        all_tags = set()
        for note in self.notes:
            all_tags.update(note.tags)
        return sorted(all_tags)

    def get_notes_by_tag(self, tag: str) -> List[Note]:
        """
        Get all notes containing a specific tag.

        Args:
            tag: Tag to filter by

        Returns:
            List of matching notes
        """
        tag_normalized = tag.strip().lower()
        return [note for note in self.notes if tag_normalized in note.tags]

    def get_notes_by_priority(self, priority: str) -> List[Note]:
        """
        Get all notes with a specific priority.

        Args:
            priority: Priority level to filter by

        Returns:
            List of matching notes
        """
        return [note for note in self.notes if note.priority == priority]

    def get_note_count(self) -> int:
        """
        Get total number of notes.

        Returns:
            Note count
        """
        return len(self.notes)

    def bulk_delete_by_tag(self, tag: str) -> int:
        """
        Delete all notes with a specific tag.

        Args:
            tag: Tag to filter by

        Returns:
            Number of notes deleted
        """
        tag_normalized = tag.strip().lower()
        notes_to_delete = [note for note in self.notes if tag_normalized in note.tags]
        count = len(notes_to_delete)

        for note in notes_to_delete:
            self.notes.remove(note)

        if count > 0:
            self.save_notes()

        return count

    def get_statistics(self) -> dict:
        """
        Get statistics about notes collection.

        Returns:
            Dictionary with various statistics
        """
        total_notes = len(self.notes)
        if total_notes == 0:
            return {
                "total_notes": 0,
                "total_tags": 0,
                "total_words": 0,
                "priority_breakdown": {},
                "avg_words_per_note": 0,
            }

        priority_counts = {"high": 0, "medium": 0, "low": 0, "none": 0}
        total_words = 0

        for note in self.notes:
            priority_counts[note.priority] += 1
            total_words += note.word_count

        return {
            "total_notes": total_notes,
            "total_tags": len(self.get_all_tags()),
            "total_words": total_words,
            "priority_breakdown": priority_counts,
            "avg_words_per_note": total_words // total_notes if total_notes > 0 else 0,
        }
