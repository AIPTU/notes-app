"""
Custom exceptions for the Notes application.
"""


class NoteError(Exception):
    """Base exception for note-related errors."""

    pass


class NoteNotFoundError(NoteError):
    """Raised when a note cannot be found."""

    def __init__(self, note_id: str):
        self.note_id = note_id
        super().__init__(f"Note with ID '{note_id}' not found")


class InvalidNoteDataError(NoteError):
    """Raised when note data is invalid."""

    def __init__(self, message: str):
        super().__init__(f"Invalid note data: {message}")


class StorageError(Exception):
    """Base exception for storage-related errors."""

    pass


class StorageReadError(StorageError):
    """Raised when storage cannot be read."""

    def __init__(self, path: str, reason: str):
        self.path = path
        super().__init__(f"Failed to read from '{path}': {reason}")


class StorageWriteError(StorageError):
    """Raised when storage cannot be written."""

    def __init__(self, path: str, reason: str):
        self.path = path
        super().__init__(f"Failed to write to '{path}': {reason}")


class BackupError(StorageError):
    """Raised when backup operations fail."""

    def __init__(self, message: str):
        super().__init__(f"Backup failed: {message}")
