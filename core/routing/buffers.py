from typing import Dict, Optional, Any
import uuid
from core.error_handler import get_logger

logger = get_logger("buffer_manager")

class BufferManager:
    """
    Manages raw data storage to ensure zero-copy (pass-by-reference).
    In Phase 5 Python Native implementation, this holds the objects.
    """
    def __init__(self):
        self._buffers: Dict[str, Any] = {} # Key -> Data Object

    def store(self, data: Any) -> str:
        """Store data and return a reference key."""
        key = str(uuid.uuid4())
        self._buffers[key] = data
        # logger.debug(f"Stored buffer {key} ({type(data)})")
        return key

    def retrieve(self, key: str) -> Optional[Any]:
        """Retrieve data by reference."""
        return self._buffers.get(key)

    def delete(self, key: str):
        if key in self._buffers:
            del self._buffers[key]

    def clear(self):
        self._buffers.clear()

buffer_manager = BufferManager()
