import argparse
import sys

from notes import JsonNoteRepository, NoteNotFoundError, NoteService


def build_service() -> NoteService:
    return NoteService(JsonNoteRepository("notes.json"))


def cmd_create(args, service: NoteService):
    note = service.create(args.title, args.content or "")
    print(f"Created note [{note.id}]: {note.title}")


def cmd_list(args, service: NoteService):
    notes = service.list_all()
    if not notes:
        print("No notes found.")
        return
    for note in notes:
        print(f"[{note.id}] {note.title}  ({note.updated_at})")


def cmd_get(args, service: NoteService):
    try:
        note = service.get(args.id)
        print(f"ID      : {note.id}")
        print(f"Title   : {note.title}")
        print(f"Content : {note.content}")
        print(f"Created : {note.created_at}")
        print(f"Updated : {note.updated_at}")
    except NoteNotFoundError as e:
        print(e, file=sys.stderr)
        sys.exit(1)


def cmd_update(args, service: NoteService):
    try:
        note = service.update(args.id, title=args.title, content=args.content)
        print(f"Updated note [{note.id}]: {note.title}")
    except NoteNotFoundError as e:
        print(e, file=sys.stderr)
        sys.exit(1)


def cmd_delete(args, service: NoteService):
    try:
        service.delete(args.id)
        print(f"Deleted note [{args.id}].")
    except NoteNotFoundError as e:
        print(e, file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Notes CRUD CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_create = sub.add_parser("create", help="Create a new note")
    p_create.add_argument("title")
    p_create.add_argument("--content", default="")
    p_create.set_defaults(func=cmd_create)

    p_list = sub.add_parser("list", help="List all notes")
    p_list.set_defaults(func=cmd_list)

    p_get = sub.add_parser("get", help="Get a note by ID")
    p_get.add_argument("id")
    p_get.set_defaults(func=cmd_get)

    p_update = sub.add_parser("update", help="Update a note")
    p_update.add_argument("id")
    p_update.add_argument("--title")
    p_update.add_argument("--content")
    p_update.set_defaults(func=cmd_update)

    p_delete = sub.add_parser("delete", help="Delete a note by ID")
    p_delete.add_argument("id")
    p_delete.set_defaults(func=cmd_delete)

    args = parser.parse_args()
    args.func(args, build_service())


if __name__ == "__main__":
    main()
