from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Callable, Awaitable
from core.event_bus import event_bus
from core.state_manager import state_manager
from core.command_router import command_router
from core.error_handler import get_logger

class BasePlugin(ABC):
    def __init__(self, manifest: Dict[str, Any]):
        self.manifest = manifest
        self.plugin_id = manifest["plugin_id"]
        self.logger = get_logger(f"plugin.{self.plugin_id}")
        self._is_active = False

    @abstractmethod
    async def initialize(self, context: Dict[str, Any]):
        """Called when the plugin is loaded."""
        pass

    @abstractmethod
    async def cleanup(self):
        """Called when the plugin is unloaded."""
        pass

    async def on_pause(self):
        """Called when plugin is paused."""
        pass

    async def on_resume(self):
        """Called when plugin is resumed."""
        pass

    async def on_settings_changed(self, new_settings: Dict[str, Any]):
        """Called when plugin settings change."""
        pass

    # --- Helper Methods ---

    def register_command(self, command: str, handler: Callable[..., Awaitable[Any]]):
        """Register a command for this plugin."""
        command_router.register(command, handler)

    async def emit(self, event_name: str, data: Dict[str, Any] = None):
        """Emit an event."""
        if data is None:
            data = {}
        await event_bus.emit(event_name, data, source=self.plugin_id)

    async def get_state(self, key: str, default: Any = None) -> Any:
        """Get value from plugin state."""
        return await state_manager.get(self.plugin_id, key, default)

    async def set_state(self, key: str, value: Any):
        """Set value in plugin state."""
        await state_manager.set(self.plugin_id, key, value)

    def log(self, message: str, level: str = "INFO"):
        """Log a message."""
        if level.upper() == "DEBUG":
            self.logger.debug(message)
        elif level.upper() == "WARNING":
            self.logger.warning(message)
        elif level.upper() == "ERROR":
            self.logger.error(message)
        else:
            self.logger.info(message)
