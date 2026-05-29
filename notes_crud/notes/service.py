from datetime import datetime
from typing import Optional

from .model import Note
from .repository import NoteRepository


class NoteNotFoundError(Exception):
    pass


class NoteService:
    def __init__(self, repository: NoteRepository):
        self._repo = repository

    def create(self, title: str, content: str) -> Note:
        if not title.strip():
            raise ValueError("Title cannot be empty.")
        note = Note(title=title.strip(), content=content)
        return self._repo.save(note)

    def get(self, note_id: str) -> Note:
        note = self._repo.find_by_id(note_id)
        if note is None:
            raise NoteNotFoundError(f"Note '{note_id}' not found.")
        return note

    def list_all(self) -> list[Note]:
        return self._repo.find_all()

    def update(self, note_id: str, title: Optional[str] = None, content: Optional[str] = None) -> Note:
        note = self.get(note_id)
        if title is not None:
            if not title.strip():
                raise ValueError("Title cannot be empty.")
            note.title = title.strip()
        if content is not None:
            note.content = content
        note.updated_at = datetime.utcnow().isoformat()
        return self._repo.save(note)

    def delete(self, note_id: str) -> None:
        if not self._repo.delete(note_id):
            raise NoteNotFoundError(f"Note '{note_id}' not found.")
