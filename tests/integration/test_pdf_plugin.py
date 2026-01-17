import pytest
import os
from pathlib import Path
from core.plugin_loader import plugin_loader
from core.state_manager import state_manager
from core.command_router import command_router
from storage.database import db

@pytest.fixture(autouse=True)
async def clean_db():
    await state_manager.initialize()
    await db.execute("DELETE FROM plugins")
    await db.execute("DELETE FROM plugin_state")
    yield

@pytest.mark.asyncio
async def test_pdf_plugin_integration():
    # 1. Discover & Load PDF Plugin
    await plugin_loader.discover_plugins()
    assert "pdf_viewer" in plugin_loader._available_plugins

    # This should trigger dependency install (mocked/real)
    # Since we already installed pymupdf manually in env, it should pass cleanly
    # or re-install harmlessly.
    success = await plugin_loader.load_plugin("pdf_viewer")
    assert success is True

    # 2. Open PDF
    pdf_path = str(Path("tests/fixtures/test_data/sample.pdf").resolve())
    result = await command_router.execute("pdf.open", {"path": pdf_path})

    assert result["status"] == "opened"
    assert result["page_count"] == 1

    # 3. Check State
    current_file = await state_manager.get("pdf_viewer", "current_file")
    assert current_file == pdf_path

    # 4. Render Page
    render_res = await command_router.execute("pdf.render_page", {"page_number": 0, "zoom": 1.0})
    assert render_res["page"] == 0
    assert "image_data" in render_res
    assert len(render_res["image_data"]) > 100 # Ensure some data returned

    # 5. Close
    await command_router.execute("pdf.close", {})
    current_file_after = await state_manager.get("pdf_viewer", "current_file")
    assert current_file_after is None
