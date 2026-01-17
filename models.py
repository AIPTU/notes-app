import uuid
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
from typing import List


class Priority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    NONE = "none"

    @classmethod
    def from_str(cls, value: str):
        try:
            return cls(value.lower())
        except ValueError:
            return cls.NONE


@dataclass
class Note:
    title: str
    content: str = ""
    tags: List[str] = field(default_factory=list)
    priority: Priority = Priority.NONE
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=datetime.now)
    modified_at: datetime = field(default_factory=datetime.now)
    word_count: int = field(init=False, default=0)

    def __post_init__(self):
        self.title = self.title.strip()
        self.content = self.content.strip()
        self.tags = sorted({t.strip().lower() for t in self.tags if t.strip()})

        if isinstance(self.priority, str):
            self.priority = Priority.from_str(self.priority)

        self._update_word_count()

    def _update_word_count(self):
        self.word_count = len(f"{self.title} {self.content}".split())

    def update(self, title=None, content=None, tags=None, priority=None):
        if title is not None:
            self.title = title.strip()
        if content is not None:
            self.content = content.strip()
        if tags is not None:
            self.tags = sorted({t.strip().lower() for t in tags if t.strip()})
        if priority is not None:
            self.priority = (
                Priority.from_str(priority) if isinstance(priority, str) else priority
            )

        self.modified_at = datetime.now()
        self._update_word_count()

    def add_tags(self, new_tags: List[str]):
        self.tags = sorted(
            set(self.tags) | {t.strip().lower() for t in new_tags if t.strip()}
        )
        self.modified_at = datetime.now()

    def remove_tags(self, tags_to_remove: List[str]):
        remove_set = {t.strip().lower() for t in tags_to_remove}
        self.tags = sorted(set(self.tags) - remove_set)
        self.modified_at = datetime.now()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "tags": self.tags,
            "priority": self.priority.value,
            "created_at": self.created_at.isoformat(),
            "modified_at": self.modified_at.isoformat(),
            "word_count": self.word_count,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Note":
        note = cls(
            title=data["title"],
            content=data.get("content", ""),
            tags=data.get("tags", []),
            priority=Priority.from_str(data.get("priority", "none")),
            id=data.get("id"),
            created_at=datetime.fromisoformat(data["created_at"]),
            modified_at=datetime.fromisoformat(data["modified_at"]),
        )
        return note
