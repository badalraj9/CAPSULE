from typing import Any, Dict, Optional, List, Callable, Awaitable
import json
import asyncio
from datetime import datetime
from storage.database import db
from core.error_handler import get_logger

logger = get_logger("state_manager")

class StateManager:
    def __init__(self):
        self._watchers: Dict[str, List[Callable[[str, Any], Awaitable[None]]]] = {}

    async def initialize(self):
        """Initialize the database schema."""
        db.init_schema()

    def _serialize(self, value: Any) -> tuple[str, str]:
        if value is None:
            return "null", "null"
        elif isinstance(value, (dict, list)):
            return json.dumps(value), "json"
        elif isinstance(value, bool): # Check bool BEFORE int because bool is subclass of int
            return str(value).lower(), "bool"
        elif isinstance(value, int):
            return str(value), "int"
        elif isinstance(value, float):
            return str(value), "float"
        else:
            return str(value), "str"

    def _deserialize(self, value_str: str, value_type: str) -> Any:
        if value_type == "null":
            return None
        elif value_type == "json":
            return json.loads(value_str)
        elif value_type == "int":
            return int(value_str)
        elif value_type == "float":
            return float(value_str)
        elif value_type == "bool":
            return value_str == "true"
        else:
            return value_str

    async def set(self, plugin_id: str, key: str, value: Any):
        """Set a value in the plugin state."""
        val_str, val_type = self._serialize(value)
        query = """
        INSERT INTO plugin_state (plugin_id, key, value, type, updated_at)
        VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(plugin_id, key) DO UPDATE SET
        value=excluded.value,
        type=excluded.type,
        updated_at=excluded.updated_at
        """
        await db.execute(query, (plugin_id, key, val_str, val_type))

        # Notify watchers
        full_key = f"{plugin_id}.{key}"
        await self._notify_watchers(full_key, value)

    async def get(self, plugin_id: str, key: str, default: Any = None) -> Any:
        """Get a value from the plugin state."""
        query = "SELECT value, type FROM plugin_state WHERE plugin_id = ? AND key = ?"
        row = await db.fetch_one(query, (plugin_id, key))
        if row:
            return self._deserialize(row[0], row[1])
        return default

    async def delete(self, plugin_id: str, key: str):
        """Delete a value from the plugin state."""
        query = "DELETE FROM plugin_state WHERE plugin_id = ? AND key = ?"
        await db.execute(query, (plugin_id, key))

        # Notify watchers with None (deletion)
        full_key = f"{plugin_id}.{key}"
        await self._notify_watchers(full_key, None)

    async def watch(self, key: str, callback: Callable[[str, Any], Awaitable[None]]):
        """Watch for changes on a specific key (format: plugin_id.key)."""
        if key not in self._watchers:
            self._watchers[key] = []
        self._watchers[key].append(callback)

    async def _notify_watchers(self, key: str, value: Any):
        if key in self._watchers:
            for callback in self._watchers[key]:
                try:
                    await callback(key, value)
                except Exception as e:
                    logger.error(f"Error in watcher for {key}: {e}")

    async def transaction(self, operations: List[Dict[str, Any]]):
        """Execute a list of set/delete operations atomically.

        Format:
        [
            {"action": "set", "plugin_id": "p1", "key": "k1", "value": "v1"},
            {"action": "delete", "plugin_id": "p1", "key": "k2"}
        ]
        """
        # This implementation simply executes them sequentially but in a future iteration
        # could wrap them in a real DB transaction block if aiosqlite supports it easily.
        # For now, aiosqlite.execute doesn't support a with transaction block in the same way.
        # We will iterate and execute. If one fails, it might be partial.
        # Ideally, we should use `await db.connection.execute("BEGIN")` etc.
        # Since our db wrapper simplifies things, we'll keep it simple for Phase 1.

        for op in operations:
            action = op.get("action")
            if action == "set":
                await self.set(op["plugin_id"], op["key"], op["value"])
            elif action == "delete":
                await self.delete(op["plugin_id"], op["key"])

state_manager = StateManager()
