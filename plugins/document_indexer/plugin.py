import sqlite3
import os
from pathlib import Path
from typing import Dict, Any, List
from plugins.base_plugin import BasePlugin
from core.routing.artifacts import artifact_registry
from core.routing.buffers import buffer_manager
import fitz # For text extraction if needed, or assume artifact is text?

class IndexerPlugin(BasePlugin):
    async def initialize(self, context: Dict[str, Any]):
        self.log("Initializing Document Indexer")

        # Setup local FTS database
        self.db_path = Path("storage/indexer.db")
        self._init_db()

        self.register_command("indexer.index", self.index_document)
        self.register_command("indexer.index_artifact", self.index_artifact)
        self.register_command("indexer.search", self.search)

    async def cleanup(self):
        self.log("Cleaning up Document Indexer")

    def _init_db(self):
        self.db_path.parent.mkdir(exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS docs USING fts5(
                    path,
                    content
                )
            """)

    async def index_document(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Index a document by path and content string.
        """
        path = args.get("path")
        content = args.get("content")

        if not path or not content:
            raise ValueError("Path and content required")

        self._write_to_db(path, content)
        self.log(f"Indexed document: {path}")
        return {"status": "indexed", "path": path}

    async def index_artifact(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Index an artifact (Zero-Copy flow).
        Args:
            artifact_id: str
        """
        aid = args.get("artifact_id")
        artifact = artifact_registry.get(aid)
        if not artifact:
            raise ValueError("Artifact not found")

        data = buffer_manager.retrieve(artifact.data_ref)
        if not data:
            raise ValueError("Artifact data missing")

        # If binary PDF, extract text
        content = ""
        path = artifact.metadata.get("filename", f"artifact:{aid}")

        if artifact.type == "doc.binary":
            # Extract text from PDF bytes
            # PyMuPDF can open from bytes
            with fitz.open(stream=data, filetype="pdf") as doc:
                for page in doc:
                    content += page.get_text()
        elif artifact.type == "text.plain":
            content = data if isinstance(data, str) else data.decode("utf-8")
        else:
            raise ValueError(f"Unsupported artifact type: {artifact.type}")

        self._write_to_db(path, content)
        self.log(f"Indexed artifact: {aid}")
        return {"status": "indexed", "artifact_id": aid}

    def _write_to_db(self, path: str, content: str):
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM docs WHERE path = ?", (path,))
            cur.execute("INSERT INTO docs (path, content) VALUES (?, ?)", (path, content))
            conn.commit()

    async def search(self, args: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Search for query.
        """
        query = args.get("query")
        if not query:
            return []

        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("SELECT path, snippet(docs, 1, '<b>', '</b>', '...', 10) FROM docs WHERE docs MATCH ? ORDER BY rank", (query,))
            results = [{"path": row[0], "snippet": row[1]} for row in cur.fetchall()]

        return results
