import sqlite3
from pathlib import Path
from typing import Dict, Any, List
from plugins.base_plugin import BasePlugin
from core.event_bus import Event

class GraphPlugin(BasePlugin):
    async def initialize(self, context: Dict[str, Any]):
        self.log("Initializing Knowledge Graph")
        self.db_path = Path("storage/graph.db")
        self._init_db()

        self.register_command("graph.add_node", self.add_node)
        self.register_command("graph.add_edge", self.add_edge)
        self.register_command("graph.query", self.query_graph)

        # Auto-build graph from events
        from core.event_bus import event_bus
        event_bus.subscribe("pdf.opened", self.on_pdf_opened)
        event_bus.subscribe("notes.created", self.on_note_created)

    async def cleanup(self):
        self.log("Cleaning up Knowledge Graph")

    def _init_db(self):
        self.db_path.parent.mkdir(exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS nodes (
                    id TEXT PRIMARY KEY,
                    type TEXT,
                    label TEXT,
                    data TEXT
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS edges (
                    source TEXT,
                    target TEXT,
                    type TEXT,
                    weight REAL,
                    FOREIGN KEY(source) REFERENCES nodes(id),
                    FOREIGN KEY(target) REFERENCES nodes(id),
                    PRIMARY KEY (source, target, type)
                )
            """)

    async def on_pdf_opened(self, event: Event):
        path = event.data.get("path")
        if path:
            # Add Document Node
            await self.add_node({
                "id": path,
                "type": "document",
                "label": Path(path).name
            })

    async def on_note_created(self, event: Event):
        note_id = event.data.get("id")
        # In a real system, we'd need the note content/file_path here.
        # Ideally, the event data should contain more info, or we query state.
        # For Phase 6 demo, we just add the node.
        await self.add_node({
            "id": note_id,
            "type": "note",
            "label": f"Note {note_id[:8]}"
        })

    async def add_node(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Add a node."""
        nid = args.get("id")
        ntype = args.get("type", "unknown")
        label = args.get("label", nid)

        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR IGNORE INTO nodes (id, type, label, data) VALUES (?, ?, ?, ?)",
                (nid, ntype, label, "")
            )
        return {"status": "added", "id": nid}

    async def add_edge(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Add an edge."""
        src = args.get("source")
        tgt = args.get("target")
        etype = args.get("type", "relates_to")

        with sqlite3.connect(self.db_path) as conn:
            # Ensure nodes exist (basic check)
            # In production, we'd enforce FKs strictly.
            conn.execute(
                "INSERT OR REPLACE INTO edges (source, target, type, weight) VALUES (?, ?, ?, ?)",
                (src, tgt, etype, 1.0)
            )
        return {"status": "connected", "source": src, "target": tgt}

    async def query_graph(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Return nodes and edges (JSON)."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            nodes = [dict(row) for row in conn.execute("SELECT * FROM nodes")]
            edges = [dict(row) for row in conn.execute("SELECT * FROM edges")]
        return {"nodes": nodes, "edges": edges}
