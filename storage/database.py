import sqlite3
import aiosqlite
from pathlib import Path
from typing import List, Optional, Any, Dict, Union
import json
from datetime import datetime

from core.config import settings
from core.error_handler import get_logger

logger = get_logger("database")

class Database:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._ensure_db_dir()

    def _ensure_db_dir(self):
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def init_schema(self):
        """Initialize the database schema using raw SQL."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # Plugins Table
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS plugins (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    plugin_id TEXT UNIQUE NOT NULL,
                    version TEXT NOT NULL,
                    status TEXT NOT NULL,
                    load_time TIMESTAMP,
                    error_msg TEXT,
                    last_error TEXT,
                    load_count INTEGER DEFAULT 0
                )
                """)

                # Plugin State Table
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS plugin_state (
                    plugin_id TEXT NOT NULL,
                    key TEXT NOT NULL,
                    value TEXT,
                    type TEXT,
                    version INTEGER DEFAULT 1,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (plugin_id, key)
                )
                """)
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_plugin_state_id ON plugin_state(plugin_id)")

                # User Settings Table
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    type TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """)

                conn.commit()
                logger.info("Database schema initialized.")
        except Exception as e:
            logger.error(f"Failed to initialize schema: {e}")
            raise

    async def execute(self, query: str, params: tuple = ()) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(query, params)
            await db.commit()

    async def fetch_one(self, query: str, params: tuple = ()) -> Optional[tuple]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(query, params) as cursor:
                return await cursor.fetchone()

    async def fetch_all(self, query: str, params: tuple = ()) -> List[tuple]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(query, params) as cursor:
                return await cursor.fetchall()

db = Database(settings.DB_PATH)
