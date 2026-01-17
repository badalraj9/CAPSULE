import pytest
from pathlib import Path
from core.plugin_loader import plugin_loader
from core.command_router import command_router
from core.state_manager import state_manager
from storage.database import db

@pytest.fixture(autouse=True)
async def clean_db():
    await state_manager.initialize()
    await db.execute("DELETE FROM plugins")
    await db.execute("DELETE FROM plugin_state")
    yield

@pytest.mark.asyncio
async def test_multi_plugin_workflow():
    # 1. Load All Plugins
    await plugin_loader.discover_plugins()
    await plugin_loader.load_all()

    assert "pdf_viewer" in plugin_loader._loaded_plugins
    assert "note_taking" in plugin_loader._loaded_plugins
    assert "citation_manager" in plugin_loader._loaded_plugins

    # 2. Open PDF (Triggers event)
    pdf_path = str(Path("tests/fixtures/test_data/sample.pdf").resolve())
    await command_router.execute("pdf.open", {"path": pdf_path})

    # Wait for event propagation (async) - NoteTakingPlugin should set current_pdf
    # In a real async system, we might need a small sleep or a wait_for_event helper.
    # But since all handlers are awaited in `emit`, it should happen before execute returns?
    # Wait, `emit` uses `asyncio.gather`, so yes, it awaits handlers.

    # 3. Create Note (implicit context)
    # The note taking plugin should have caught `pdf.opened` and set `current_pdf`
    # Let's verify context first (internal state via hack or just assume)
    # Actually, we can just create a note without `file_path` and see if it picks it up.

    note_res = await command_router.execute("notes.create", {"content": "This is a test note."})
    assert note_res["file_path"] == pdf_path

    # 4. Add Citation
    cit_res = await command_router.execute("citations.add", {
        "source": "CAPSULE Manual",
        "author": "Jules",
        "year": 2024
    })

    # 5. Verify Persistence
    # Reload plugins (simulate restart)
    await plugin_loader.unload_plugin("note_taking")
    await plugin_loader.load_plugin("note_taking")

    notes = await command_router.execute("notes.list", {"file_path": pdf_path})
    assert len(notes) == 1
    assert notes[0]["content"] == "This is a test note."

    citations = await command_router.execute("citations.list", {})
    assert len(citations) == 1
    assert citations[0]["author"] == "Jules"
