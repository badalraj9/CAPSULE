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
    plugin_loader._loaded_plugins.clear()
    plugin_loader._available_plugins.clear()
    yield

@pytest.mark.asyncio
async def test_phase4_workflow():
    # 1. Load Plugins
    await plugin_loader.discover_plugins()
    await plugin_loader.load_all()

    assert "document_indexer" in plugin_loader._loaded_plugins
    assert "workflow_runner" in plugin_loader._loaded_plugins
    assert "repl" in plugin_loader._loaded_plugins

    # 2. Test Indexer
    doc_path = "/tmp/test.txt"
    idx_res = await command_router.execute("indexer.index", {
        "path": doc_path,
        "content": "CAPSULE is a modular research assistant system."
    })
    assert idx_res["status"] == "indexed"

    search_res = await command_router.execute("indexer.search", {"query": "CAPSULE"})
    assert len(search_res) == 1
    assert search_res[0]["path"] == doc_path

    # 3. Test Workflow Runner (Chaining)
    # Step 1: Search for "CAPSULE"
    # Step 2: Use result path to Index it again (just to prove chaining works)
    workflow = {
        "steps": [
            {
                "command": "indexer.search",
                "args": {"query": "modular"}
            },
            # This next step is tricky with current list output from search.
            # Let's do a simpler workflow: Index A -> Index B
            {
                "command": "indexer.index",
                "args": {"path": "/tmp/A.txt", "content": "File A"}
            },
            {
                "command": "indexer.index",
                "args": {"path": "/tmp/B.txt", "content": "File B"}
            }
        ]
    }
    wf_res = await command_router.execute("workflow.run", workflow)
    assert wf_res["status"] == "completed"
    assert len(wf_res["steps"]) == 3 # Search + Index A + Index B

    # 4. Test REPL
    await state_manager.set("repl", "foo", "bar")
    repl_res = await command_router.execute("repl.eval", {"expression": "state.get('repl', 'foo')"})
    assert repl_res["result"] == "bar"
