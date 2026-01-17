import os
from pathlib import Path
from typing import List

class Config:
    APP_NAME: str = "CAPSULE"
    VERSION: str = "0.1.0"

    # Paths
    # __file__ = core/config/settings.py
    # parent = core/config
    # parent.parent = core
    # parent.parent.parent = root
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    PLUGINS_DIR: Path = BASE_DIR / "plugins"
    STORAGE_DIR: Path = BASE_DIR / "storage"
    DB_PATH: Path = STORAGE_DIR / "app.db"

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    # Event Bus
    MAX_EVENT_HISTORY: int = 1000

    # Plugin Loader
    PLUGIN_LOAD_TIMEOUT: int = 10  # seconds

    # API
    API_HOST: str = "127.0.0.1"
    API_PORT: int = 8000

settings = Config()
