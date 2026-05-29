import json
import os
from abc import ABC, abstractmethod
from typing import Optional

from .model import Note


class NoteRepository(ABC):
    @abstractmethod
    def save(self, note: Note) -> Note: ...

    @abstractmethod
    def find_by_id(self, note_id: str) -> Optional[Note]: ...

    @abstractmethod
    def find_all(self) -> list[Note]: ...

    @abstractmethod
    def delete(self, note_id: str) -> bool: ...


class JsonNoteRepository(NoteRepository):
    def __init__(self, filepath: str = "notes.json"):
        self._filepath = filepath
        self._ensure_file()

    def _ensure_file(self):
        if not os.path.exists(self._filepath):
            with open(self._filepath, "w") as f:
                json.dump([], f)

    def _load(self) -> dict[str, dict]:
        with open(self._filepath, "r") as f:
            records = json.load(f)
        return {r["id"]: r for r in records}

    def _persist(self, store: dict[str, dict]):
        with open(self._filepath, "w") as f:
            json.dump(list(store.values()), f, indent=2)

    def save(self, note: Note) -> Note:
        store = self._load()
        store[note.id] = note.to_dict()
        self._persist(store)
        return note

    def find_by_id(self, note_id: str) -> Optional[Note]:
        store = self._load()
        record = store.get(note_id)
        return Note.from_dict(record) if record else None

    def find_all(self) -> list[Note]:
        store = self._load()
        return [Note.from_dict(r) for r in store.values()]

    def delete(self, note_id: str) -> bool:
        store = self._load()
        if note_id not in store:
            return False
        del store[note_id]
        self._persist(store)
        return True
