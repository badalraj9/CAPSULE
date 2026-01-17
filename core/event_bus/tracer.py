import msgpack
import asyncio
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime
from core.event_bus.bus import event_bus, Event # Changed from core.event_bus to core.event_bus.bus
from core.config import settings
from core.error_handler import get_logger

logger = get_logger("event_tracer")

class EventTracer:
    def __init__(self):
        self.log_path = settings.STORAGE_DIR / "events.bin"
        self._file = None
        self._is_active = False

    async def start(self):
        self._is_active = True
        self.log_path.parent.mkdir(exist_ok=True)
        # Append mode binary
        self._file = open(self.log_path, "ab")
        event_bus.subscribe("*", self._log_event)
        logger.info(f"Event Tracer started. Logging to {self.log_path}")

    async def stop(self):
        self._is_active = False
        if self._file:
            self._file.close()
            self._file = None

    async def _log_event(self, event: Event):
        if not self._is_active or not self._file:
            return

        try:
            # Pack event
            data = {
                "name": event.name,
                "data": event.data,
                "source": event.source,
                "timestamp": event.timestamp,
                "priority": event.priority.value
            }
            packed = msgpack.packb(data)
            self._file.write(packed)
            self._file.flush()
        except Exception as e:
            logger.error(f"Failed to trace event: {e}")

    def replay(self) -> List[Dict[str, Any]]:
        """Read and return all events."""
        if not self.log_path.exists():
            return []

        events = []
        with open(self.log_path, "rb") as f:
            unpacker = msgpack.Unpacker(f)
            for unpacked in unpacker:
                events.append(unpacked)
        return events

event_tracer = EventTracer()
