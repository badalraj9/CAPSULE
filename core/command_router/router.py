from typing import Dict, Any, Callable, Awaitable, Optional
from core.error_handler import get_logger

logger = get_logger("command_router")

class CommandRouter:
    def __init__(self):
        self._handlers: Dict[str, Callable[[Dict[str, Any]], Awaitable[Any]]] = {}

    def register(self, command: str, handler: Callable[[Dict[str, Any]], Awaitable[Any]]):
        """Register a command handler.

        Args:
            command: The command string (e.g., 'pdf.open')
            handler: Async function taking a dict of args and returning a result.
        """
        if command in self._handlers:
            logger.warning(f"Overwriting handler for command: {command}")
        self._handlers[command] = handler
        logger.debug(f"Registered command: {command}")

    def unregister(self, command: str):
        if command in self._handlers:
            del self._handlers[command]
            logger.debug(f"Unregistered command: {command}")

    async def execute(self, command: str, args: Dict[str, Any] = None) -> Any:
        """Execute a command."""
        if args is None:
            args = {}

        if command not in self._handlers:
            logger.error(f"Command not found: {command}")
            raise ValueError(f"Command not found: {command}")

        try:
            handler = self._handlers[command]
            logger.info(f"Executing command: {command}")
            return await handler(args)
        except Exception as e:
            logger.error(f"Error executing {command}: {e}")
            raise e

command_router = CommandRouter()
