import uuid
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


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

    def __post_init__(self):
        self.title = self.title.strip()
        self.content = self.content.strip()
        self.tags = sorted(list({t.strip().lower() for t in self.tags if t.strip()}))
        self.word_count = len(f"{self.title} {self.content}".split())

    def to_dict(self) -> dict:
        data = self.__dict__.copy()
        data["priority"] = self.priority.value
        data["created_at"] = self.created_at.isoformat()
        data["modified_at"] = self.modified_at.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Note":
        return cls(
            title=data["title"],
            content=data.get("content", ""),
            tags=data.get("tags", []),
            priority=Priority.from_str(data.get("priority", "none")),
            id=data.get("id"),
            created_at=datetime.fromisoformat(data["created_at"]),
            modified_at=datetime.fromisoformat(data["modified_at"]),
        )
