import pytest
import os
import shutil
from pathlib import Path
from core.plugin_loader import plugin_loader
from core.command_router import command_router
from core.state_manager import state_manager
from core.event_bus import event_bus
from core.event_bus.tracer import event_tracer
from storage.database import db

@pytest.fixture(autouse=True)
async def clean_env():
    await state_manager.initialize()
    await db.execute("DELETE FROM plugins")
    await db.execute("DELETE FROM plugin_state")
    plugin_loader._loaded_plugins.clear()
    plugin_loader._available_plugins.clear()

    # Clean binary logs
    if event_tracer._file:
        await event_tracer.stop()
    if event_tracer.log_path.exists():
        os.remove(event_tracer.log_path)

    yield
    if event_tracer._file:
        await event_tracer.stop()

@pytest.mark.asyncio
async def test_phase6_7_integration():
    # 1. Start Tracer
    await event_tracer.start()

    # 2. Load Plugins
    await plugin_loader.discover_plugins()
    await plugin_loader.load_all()

    # 3. PDF Zero-Copy Flow
    pdf_path = str(Path("tests/fixtures/test_data/sample.pdf").resolve())
    await command_router.execute("pdf.open", {"path": pdf_path})

    # Export Artifact (Zero Copy)
    export_res = await command_router.execute("pdf.export_artifact", {})
    aid = export_res["artifact_id"]
    assert aid

    # Index Artifact
    idx_res = await command_router.execute("indexer.index_artifact", {"artifact_id": aid})
    assert idx_res["status"] == "indexed"

    # 4. Knowledge Graph
    # Should have auto-created node for PDF (via event)
    graph_res = await command_router.execute("graph.query", {})
    nodes = graph_res["nodes"]
    # Check if PDF node exists
    pdf_node = next((n for n in nodes if n["id"] == pdf_path), None)
    assert pdf_node is not None
    assert pdf_node["type"] == "document"

    # Add Edge manually
    await command_router.execute("graph.add_node", {"id": "concept_x", "type": "concept"})
    await command_router.execute("graph.add_edge", {"source": pdf_path, "target": "concept_x"})

    # 5. Radar
    # Add citation first
    await command_router.execute("citations.add", {"source": "S", "author": "A", "year": 2020})
    radar = await command_router.execute("radar.analyze", {})
    assert radar["total_citations"] == 1
    assert radar["top_authors"][0][0] == "A"

    # 6. Verify Tracer
    await event_tracer.stop()
    events = event_tracer.replay()
    assert len(events) > 0
    # Check for specific event names in binary log
    event_names = [e["name"] for e in events]
    assert "pdf.opened" in event_names
    # assert "pdf.page_rendered" not in event_names # We didn't render
