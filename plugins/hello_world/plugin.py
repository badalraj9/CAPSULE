from typing import Dict, Any
from plugins.base_plugin import BasePlugin
from core.event_bus import Event

class HelloWorldPlugin(BasePlugin):
    async def initialize(self, context: Dict[str, Any]):
        self.log("Initializing Hello World Plugin")

        # Subscribe to system startup (or other events)
        # For Phase 1, we assume the system emits 'system.startup'
        # But we can also trigger our own logic immediately

        await self.emit("test.greeting", {"message": "Hello from CAPSULE!"})

        # State test
        count = await self.get_state("greeting_count", 0)
        await self.set_state("greeting_count", count + 1)
        self.log(f"Greeting count: {count + 1}")

    async def cleanup(self):
        self.log("Cleaning up Hello World Plugin")

    # Command handler (simulated for Phase 1 as we don't have a full router yet)
    async def greet_command(self):
        return f"Hello from {self.plugin_id}"
