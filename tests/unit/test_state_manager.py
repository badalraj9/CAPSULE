import pytest
import os
from core.state_manager import state_manager
from storage.database import db

@pytest.fixture(autouse=True)
async def setup_db():
    # Use in-memory DB or temp file for testing?
    # For now, we are using the file defined in settings.
    # Ideally, we should mock settings or use a different DB path.
    # But for simplicity in Phase 1, we just init schema.
    await state_manager.initialize()
    # Clean tables
    await db.execute("DELETE FROM plugin_state")
    yield

@pytest.mark.asyncio
async def test_set_get_state():
    await state_manager.set("p1", "k1", "value1")
    val = await state_manager.get("p1", "k1")
    assert val == "value1"

@pytest.mark.asyncio
async def test_state_persistence_types():
    await state_manager.set("p1", "int", 123)
    await state_manager.set("p1", "bool", True)
    await state_manager.set("p1", "json", {"a": 1})

    assert await state_manager.get("p1", "int") == 123
    assert await state_manager.get("p1", "bool") is True
    assert (await state_manager.get("p1", "json"))["a"] == 1

@pytest.mark.asyncio
async def test_delete_state():
    await state_manager.set("p1", "k1", "v")
    await state_manager.delete("p1", "k1")
    assert await state_manager.get("p1", "k1") is None

@pytest.mark.asyncio
async def test_watcher():
    events = []
    async def cb(key, val):
        events.append((key, val))

    await state_manager.watch("p1.k1", cb)
    await state_manager.set("p1", "k1", "new")

    assert len(events) == 1
    assert events[0] == ("p1.k1", "new")
