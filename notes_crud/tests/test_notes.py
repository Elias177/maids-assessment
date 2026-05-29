import pytest

from notes import NoteNotFoundError, NoteService
from notes.repository import NoteRepository
from notes.model import Note
from typing import Optional


class InMemoryNoteRepository(NoteRepository):
    def __init__(self):
        self._store: dict[str, Note] = {}

    def save(self, note: Note) -> Note:
        self._store[note.id] = note
        return note

    def find_by_id(self, note_id: str) -> Optional[Note]:
        return self._store.get(note_id)

    def find_all(self) -> list[Note]:
        return list(self._store.values())

    def delete(self, note_id: str) -> bool:
        if note_id not in self._store:
            return False
        del self._store[note_id]
        return True


@pytest.fixture
def service():
    return NoteService(InMemoryNoteRepository())


def test_create_note(service):
    note = service.create("Shopping List", "Milk, Eggs")
    assert note.id
    assert note.title == "Shopping List"
    assert note.content == "Milk, Eggs"


def test_create_strips_title_whitespace(service):
    note = service.create("  Hello  ", "")
    assert note.title == "Hello"


def test_create_empty_title_raises(service):
    with pytest.raises(ValueError):
        service.create("   ", "content")


def test_get_existing_note(service):
    created = service.create("Title", "Body")
    fetched = service.get(created.id)
    assert fetched.id == created.id


def test_get_missing_note_raises(service):
    with pytest.raises(NoteNotFoundError):
        service.get("nonexistent-id")


def test_list_all(service):
    service.create("Note 1", "")
    service.create("Note 2", "")
    assert len(service.list_all()) == 2


def test_update_title(service):
    note = service.create("Old Title", "Content")
    updated = service.update(note.id, title="New Title")
    assert updated.title == "New Title"
    assert updated.content == "Content"


def test_update_content(service):
    note = service.create("Title", "Old content")
    updated = service.update(note.id, content="New content")
    assert updated.content == "New content"


def test_update_missing_note_raises(service):
    with pytest.raises(NoteNotFoundError):
        service.update("bad-id", title="X")


def test_delete_note(service):
    note = service.create("To Delete", "")
    service.delete(note.id)
    assert len(service.list_all()) == 0


def test_delete_missing_note_raises(service):
    with pytest.raises(NoteNotFoundError):
        service.delete("bad-id")
