import pytest
from core.plugin_loader import plugin_loader
from core.state_manager import state_manager
from core.event_bus import event_bus
from storage.database import db

@pytest.fixture(autouse=True)
async def setup_system():
    await state_manager.initialize()
    # Clean plugins table
    await db.execute("DELETE FROM plugins")
    yield

@pytest.mark.asyncio
async def test_hello_world_lifecycle():
    # 1. Discover
    await plugin_loader.discover_plugins()
    assert "hello_world" in plugin_loader._available_plugins

    # 2. Load
    success = await plugin_loader.load_plugin("hello_world")
    assert success is True
    assert "hello_world" in plugin_loader._loaded_plugins

    # 3. Verify State (Plugin increments count on init)
    count = await state_manager.get("hello_world", "greeting_count")
    assert count == 1

    # 4. Reload
    await plugin_loader.reload_plugin("hello_world")
    count_after = await state_manager.get("hello_world", "greeting_count")
    assert count_after == 2
