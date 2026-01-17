from typing import Dict, Any, List
from datetime import datetime
import uuid
from plugins.base_plugin import BasePlugin
from core.event_bus import Event

class NoteTakingPlugin(BasePlugin):
    async def initialize(self, context: Dict[str, Any]):
        self.log("Initializing Note Taking Plugin")

        # Commands
        self.register_command("notes.create", self.create_note)
        self.register_command("notes.list", self.list_notes)
        self.register_command("notes.delete", self.delete_note)

        # Event Subscriptions
        from core.event_bus import event_bus
        event_bus.subscribe("pdf.opened", self.on_pdf_opened)

        # State
        self.current_pdf = None

    async def cleanup(self):
        self.log("Cleaning up Note Taking Plugin")
        self.current_pdf = None

    async def on_pdf_opened(self, event: Event):
        self.current_pdf = event.data.get("path")
        self.log(f"Context switched to PDF: {self.current_pdf}")

    async def create_note(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new note.
        Args:
            content: str
            file_path: Optional[str] - if not provided, uses current_pdf context
        """
        content = args.get("content")
        if not content:
            raise ValueError("Note content required")

        file_path = args.get("file_path", self.current_pdf)

        note = {
            "id": str(uuid.uuid4()),
            "content": content,
            "file_path": file_path,
            "created_at": datetime.now().isoformat()
        }

        notes = await self.get_state("notes", [])
        notes.append(note)
        await self.set_state("notes", notes)

        await self.emit("notes.created", {"id": note["id"]})
        self.log(f"Created note {note['id']}")
        return note

    async def list_notes(self, args: Dict[str, Any]) -> List[Dict[str, Any]]:
        """List all notes, optionally filtered by file_path."""
        notes = await self.get_state("notes", [])
        file_filter = args.get("file_path")
        if file_filter:
            return [n for n in notes if n.get("file_path") == file_filter]
        return notes

    async def delete_note(self, args: Dict[str, Any]) -> Dict[str, Any]:
        note_id = args.get("id")
        notes = await self.get_state("notes", [])

        new_notes = [n for n in notes if n["id"] != note_id]
        if len(new_notes) == len(notes):
             raise ValueError("Note not found")

        await self.set_state("notes", new_notes)
        return {"status": "deleted", "id": note_id}
