import fitz  # pymupdf
import base64
import uuid
from typing import Dict, Any, Optional
from pathlib import Path
from plugins.base_plugin import BasePlugin
from core.routing.artifacts import Artifact, artifact_registry
from core.routing.buffers import buffer_manager

class PDFViewerPlugin(BasePlugin):
    def __init__(self, manifest):
        super().__init__(manifest)
        self.doc = None
        self.current_path = None

    async def initialize(self, context: Dict[str, Any]):
        self.log("Initializing PDF Viewer")

        # Commands
        self.register_command("pdf.open", self.open_pdf)
        self.register_command("pdf.render_page", self.render_page)
        self.register_command("pdf.get_metadata", self.get_metadata)
        self.register_command("pdf.close", self.close_pdf)
        self.register_command("pdf.export_artifact", self.export_artifact)

    async def cleanup(self):
        if self.doc:
            self.doc.close()
            self.doc = None

    async def open_pdf(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Open a PDF file.
        Args:
            path: str - Path to the PDF file.
        """
        path = args.get("path")
        if not path:
            raise ValueError("Path is required")

        try:
            if self.doc:
                self.doc.close()

            # PyMuPDF uses mmap by default when passing a filename
            self.doc = fitz.open(path)
            self.current_path = path

            # Save state
            await self.set_state("current_file", path)
            await self.set_state("page_count", self.doc.page_count)

            self.log(f"Opened PDF: {path}")
            await self.emit("pdf.opened", {"path": path, "pages": self.doc.page_count})

            return {
                "status": "opened",
                "page_count": self.doc.page_count,
                "metadata": self.doc.metadata
            }
        except Exception as e:
            self.log(f"Error opening PDF: {e}", "ERROR")
            raise

    async def render_page(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Render a specific page to Base64 image (PNG).
        Args:
            page_number: int (0-based)
            zoom: float (default 1.0)
        """
        if not self.doc:
            raise RuntimeError("No PDF opened")

        page_num = args.get("page_number", 0)
        zoom = args.get("zoom", 1.0)

        if page_num < 0 or page_num >= self.doc.page_count:
            raise ValueError(f"Invalid page number. Max is {self.doc.page_count - 1}")

        try:
            page = self.doc.load_page(page_num)
            mat = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=mat)
            img_data = pix.tobytes("png")
            b64_img = base64.b64encode(img_data).decode("utf-8")

            # Update state
            await self.set_state("current_page", page_num)
            await self.emit("pdf.page_rendered", {"page": page_num})

            return {
                "page": page_num,
                "image_data": b64_img, # Base64 string
                "format": "png",
                "width": pix.width,
                "height": pix.height
            }
        except Exception as e:
            self.log(f"Error rendering page: {e}", "ERROR")
            raise

    async def get_metadata(self, args: Dict[str, Any]) -> Dict[str, Any]:
        if not self.doc:
            raise RuntimeError("No PDF opened")
        return self.doc.metadata

    async def close_pdf(self, args: Dict[str, Any]) -> Dict[str, Any]:
        if self.doc:
            self.doc.close()
            self.doc = None
            self.current_path = None
            await self.set_state("current_file", None)
            await self.emit("pdf.closed", {})
        return {"status": "closed"}

    async def export_artifact(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a 'doc.binary' artifact for the currently open PDF.
        Zero-copy: Reads the file bytes (or mmap) into BufferManager.
        """
        if not self.current_path:
            raise RuntimeError("No PDF opened")

        try:
            # Read file content
            # For strict zero-copy with mmap, we could pass the mmap object,
            # but simplest safe way for now is reading bytes into memory buffer.
            # Python's bytes are immutable and efficient.
            with open(self.current_path, "rb") as f:
                data = f.read()

            ref_key = buffer_manager.store(data)

            artifact = Artifact(
                id=str(uuid.uuid4()),
                type="doc.binary",
                data_ref=ref_key,
                source_plugin=self.plugin_id,
                metadata={"filename": str(self.current_path), "format": "pdf"}
            )
            artifact_registry.register(artifact)

            self.log(f"Exported artifact: {artifact.id}")
            return {"artifact_id": artifact.id}

        except Exception as e:
            self.log(f"Error exporting artifact: {e}", "ERROR")
            raise
