"""
Note management business logic.
"""

from typing import List, Optional, Dict
from notes.models.note import Note
from notes.storage.storage import Storage
from notes.utils.performance import Cache
from notes.exceptions import NoteNotFoundError


class NoteManager:
    """Manages note operations and persistence."""

    def __init__(self, storage: Storage, config=None):
        self.storage = storage
        self.config = config
        self.notes: List[Note] = []
        self._notes_by_id: Dict[str, Note] = {}
        self._cache = Cache()
        self.load_notes()

    def load_notes(self):
        """Load notes from storage."""
        try:
            self.notes = self.storage.load_notes()
            self._rebuild_index()
        except IOError as e:
            print(f"Failed to load notes: {e}")
            self.notes = []
            self._notes_by_id = {}

    def _rebuild_index(self):
        """Rebuild the note ID index."""
        self._notes_by_id = {note.id: note for note in self.notes}
        self._invalidate_cache()

    def save_notes(self):
        """Save notes to storage."""
        try:
            self.storage.save_notes(self.notes)
            self._invalidate_cache()
        except IOError as e:
            print(f"Failed to save notes: {e}")

    def _invalidate_cache(self):
        """Invalidate all caches when notes change."""
        self._cache.invalidate()

    def create_note(
        self,
        title: str,
        content: str = "",
        tags: Optional[List[str]] = None,
        priority: str = None,
    ) -> Note:
        """Create a new note."""
        if not title.strip():
            raise ValueError("Note title cannot be empty")

        # Use config default if priority not specified
        if priority is None and self.config:
            priority = self.config.get("default_priority", "none")
        elif priority is None:
            priority = "none"

        note = Note(title=title, content=content, tags=tags or [], priority=priority)
        self.notes.append(note)
        self._notes_by_id[note.id] = note
        self.save_notes()
        return note

    def get_note_by_id(self, note_id: str) -> Optional[Note]:
        """Retrieve a note by ID."""
        note = self._notes_by_id.get(note_id)
        if note is None:
            raise NoteNotFoundError(note_id)
        return note

    def get_all_notes(self, sort_by: str = "modified_desc") -> List[Note]:
        """Get all notes with optional sorting (cached)."""
        cache_key = f"sorted_{sort_by}"

        # Check cache first
        if self._cache.is_valid(cache_key):
            return self._cache.get(cache_key)

        # Compute and cache result
        if sort_by == "modified_desc":
            result = sorted(self.notes, key=lambda n: n.modified_at, reverse=True)
        elif sort_by == "created_desc":
            result = sorted(self.notes, key=lambda n: n.created_at, reverse=True)
        elif sort_by == "title_asc":
            result = sorted(self.notes, key=lambda n: n.title.lower())
        elif sort_by == "priority":
            priority_order = {"high": 0, "medium": 1, "low": 2, "none": 3}
            result = sorted(
                self.notes, key=lambda n: priority_order.get(n.priority.value, 3)
            )
        else:
            result = self.notes.copy()

        self._cache.set(cache_key, result)
        return result

    def update_note(
        self,
        note_id: str,
        title: Optional[str] = None,
        content: Optional[str] = None,
        tags: Optional[List[str]] = None,
        priority: Optional[str] = None,
    ) -> bool:
        """Update an existing note."""
        note = self.get_note_by_id(note_id)
        if not note:
            return False

        note.update(title=title, content=content, tags=tags, priority=priority)
        self.save_notes()
        return True

    def delete_note(self, note_id: str) -> bool:
        """Delete a note."""
        note = self.get_note_by_id(note_id)
        if not note:
            return False

        self.notes.remove(note)
        del self._notes_by_id[note_id]
        self.save_notes()
        return True

    def add_tags_to_note(self, note_id: str, tags: List[str]) -> bool:
        """Add tags to a note."""
        note = self.get_note_by_id(note_id)
        if not note:
            return False

        note.add_tags(tags)
        self.save_notes()
        return True

    def remove_tags_from_note(self, note_id: str, tags: List[str]) -> bool:
        """Remove tags from a note."""
        note = self.get_note_by_id(note_id)
        if not note:
            return False

        note.remove_tags(tags)
        self.save_notes()
        return True

    def get_all_tags(self) -> List[str]:
        """Get all unique tags (cached)."""
        cache_key = "all_tags"

        if self._cache.is_valid(cache_key):
            return self._cache.get(cache_key)

        tags = set()
        for note in self.notes:
            tags.update(note.tags)

        result = sorted(tags)
        self._cache.set(cache_key, result)
        return result

    def get_notes_by_tag(self, tag: str) -> List[Note]:
        """Get notes with a specific tag."""
        tag_normalized = tag.strip().lower()
        return [note for note in self.notes if tag_normalized in note.tags]

    def get_notes_by_priority(self, priority: str) -> List[Note]:
        """Get notes with a specific priority."""
        return [note for note in self.notes if note.priority.value == priority]

    def get_note_count(self) -> int:
        """Get total note count."""
        return len(self.notes)

    def bulk_delete_by_tag(self, tag: str) -> int:
        """Delete all notes with a specific tag."""
        tag_normalized = tag.strip().lower()
        notes_to_delete = [note for note in self.notes if tag_normalized in note.tags]
        count = len(notes_to_delete)

        for note in notes_to_delete:
            self.notes.remove(note)
            del self._notes_by_id[note.id]

        if count > 0:
            self.save_notes()

        return count

    def get_statistics(self) -> dict:
        """Get statistics about notes."""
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
        total_words = sum(note.word_count for note in self.notes)

        for note in self.notes:
            priority_counts[note.priority.value] += 1

        return {
            "total_notes": total_notes,
            "total_tags": len(self.get_all_tags()),
            "total_words": total_words,
            "priority_breakdown": priority_counts,
            "avg_words_per_note": total_words // total_notes,
        }
