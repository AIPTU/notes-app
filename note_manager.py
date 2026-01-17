from typing import List, Optional, Dict
from models import Note
from storage import Storage


class NoteManager:
    def __init__(self, storage: Storage):
        self.storage = storage
        self.notes: List[Note] = []
        self._notes_by_id: Dict[str, Note] = {}
        self.load_notes()

    def load_notes(self):
        try:
            self.notes = self.storage.load_notes()
            self._rebuild_index()
        except IOError as e:
            print(f"Gagal memuat catatan: {e}")
            self.notes = []
            self._notes_by_id = {}

    def _rebuild_index(self):
        self._notes_by_id = {note.id: note for note in self.notes}

    def save_notes(self):
        try:
            self.storage.save_notes(self.notes)
        except IOError as e:
            print(f"Gagal menyimpan catatan: {e}")

    def create_note(
        self,
        title: str,
        content: str = "",
        tags: Optional[List[str]] = None,
        priority: str = "none",
    ) -> Note:
        if not title.strip():
            raise ValueError("Judul catatan tidak boleh kosong")

        note = Note(title=title, content=content, tags=tags or [], priority=priority)
        self.notes.append(note)
        self._notes_by_id[note.id] = note
        self.save_notes()
        return note

    def get_note_by_id(self, note_id: str) -> Optional[Note]:
        return self._notes_by_id.get(note_id)

    def get_all_notes(self, sort_by: str = "modified_desc") -> List[Note]:
        if sort_by == "modified_desc":
            return sorted(self.notes, key=lambda n: n.modified_at, reverse=True)
        elif sort_by == "created_desc":
            return sorted(self.notes, key=lambda n: n.created_at, reverse=True)
        elif sort_by == "title_asc":
            return sorted(self.notes, key=lambda n: n.title.lower())
        elif sort_by == "priority":
            priority_order = {"high": 0, "medium": 1, "low": 2, "none": 3}
            return sorted(
                self.notes, key=lambda n: priority_order.get(n.priority.value, 3)
            )
        return self.notes.copy()

    def update_note(
        self,
        note_id: str,
        title: Optional[str] = None,
        content: Optional[str] = None,
        tags: Optional[List[str]] = None,
        priority: Optional[str] = None,
    ) -> bool:
        note = self.get_note_by_id(note_id)
        if not note:
            return False

        note.update(title=title, content=content, tags=tags, priority=priority)
        self.save_notes()
        return True

    def delete_note(self, note_id: str) -> bool:
        note = self.get_note_by_id(note_id)
        if not note:
            return False

        self.notes.remove(note)
        del self._notes_by_id[note_id]
        self.save_notes()
        return True

    def add_tags_to_note(self, note_id: str, tags: List[str]) -> bool:
        note = self.get_note_by_id(note_id)
        if not note:
            return False

        note.add_tags(tags)
        self.save_notes()
        return True

    def remove_tags_from_note(self, note_id: str, tags: List[str]) -> bool:
        note = self.get_note_by_id(note_id)
        if not note:
            return False

        note.remove_tags(tags)
        self.save_notes()
        return True

    def get_all_tags(self) -> List[str]:
        tags = set()
        for note in self.notes:
            tags.update(note.tags)
        return sorted(tags)

    def get_notes_by_tag(self, tag: str) -> List[Note]:
        tag_normalized = tag.strip().lower()
        return [note for note in self.notes if tag_normalized in note.tags]

    def get_notes_by_priority(self, priority: str) -> List[Note]:
        return [note for note in self.notes if note.priority.value == priority]

    def get_note_count(self) -> int:
        return len(self.notes)

    def bulk_delete_by_tag(self, tag: str) -> int:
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
