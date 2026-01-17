import pytest
import os
from pathlib import Path
from core.state_manager import state_manager
from storage.database import db
from core.config import settings
from core.plugin_loader import plugin_loader
from core.error_handler import get_logger

logger = get_logger("tests")

@pytest.fixture(autouse=True)
async def clean_db():
    # Ensure DB is deleted before each test session or reset properly
    logger.info("CLEAN_DB FIXTURE STARTING")

    await state_manager.initialize()
    await db.execute("DELETE FROM plugins")
    await db.execute("DELETE FROM plugin_state")
    await db.execute("DELETE FROM user_settings")

    # Reset in-memory plugin state
    plugin_loader._loaded_plugins.clear()
    plugin_loader._available_plugins.clear()

    # Clean Plugin specific DBs
    indexer_db = settings.STORAGE_DIR / "indexer.db"
    if indexer_db.exists():
        try:
            os.remove(indexer_db)
            logger.info(f"Removed {indexer_db}")
        except Exception as e:
            logger.error(f"Failed to remove {indexer_db}: {e}")

    graph_db = settings.STORAGE_DIR / "graph.db"
    if graph_db.exists():
        try:
            os.remove(graph_db)
            logger.info(f"Removed {graph_db}")
        except Exception as e:
            logger.error(f"Failed to remove {graph_db}: {e}")

    yield
    # Cleanup if needed
