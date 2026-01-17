import json
from pathlib import Path
from datetime import datetime
from typing import List
from models import Note


class Storage:
    def __init__(
        self,
        data_path: str = "data/notes.json",
        auto_backup: bool = True,
        backup_count: int = 5,
    ):
        self.path = Path(data_path)
        self.backup_dir = self.path.parent / "backups"
        self.auto_backup = auto_backup
        self.backup_count = backup_count
        self._init_storage()

    def _init_storage(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.save_notes([])

    def save_notes(self, notes: List[Note]):
        if self.auto_backup and self.path.exists():
            self._create_backup()

        data = [n.to_dict() for n in notes]
        temp_path = self.path.with_suffix(".tmp")
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        temp_path.replace(self.path)

    def _create_backup(self):
        self.backup_dir.mkdir(exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = self.backup_dir / f"notes_backup_{ts}.json"
        import shutil

        shutil.copy2(self.path, backup_file)

        backups = sorted(self.backup_dir.glob("notes_backup_*.json"), reverse=True)
        for old in backups[self.backup_count :]:
            old.unlink()

    def load_notes(self) -> List[Note]:
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                return [Note.from_dict(d) for d in json.load(f)]
        except (FileNotFoundError, json.JSONDecodeError):
            return []
