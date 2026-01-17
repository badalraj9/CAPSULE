from fastapi import FastAPI, WebSocket, HTTPException, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any, List
import asyncio
import json

from core.config import settings
from core.plugin_loader import plugin_loader
from core.state_manager import state_manager
from core.event_bus import event_bus, Event
from core.error_handler import get_logger
from core.command_router import command_router

logger = get_logger("api")

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="CAPSULE Core API"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup/Shutdown Events
@app.on_event("startup")
async def startup_event():
    logger.info("Starting CAPSULE Core...")
    await state_manager.initialize()
    await plugin_loader.discover_plugins()
    await plugin_loader.load_all()
    await event_bus.emit("system.startup", {}, "core")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down CAPSULE Core...")
    await event_bus.emit("system.shutdown", {}, "core")
    # Unload all plugins
    loaded = plugin_loader.get_loaded_plugins()
    for p in loaded:
        await plugin_loader.unload_plugin(p["plugin_id"])

# --- Endpoints ---

@app.get("/health")
async def health_check():
    return {"status": "ok", "version": settings.VERSION}

@app.get("/info")
async def app_info():
    return {
        "app_name": settings.APP_NAME,
        "version": settings.VERSION,
        "loaded_plugins": len(plugin_loader.get_loaded_plugins())
    }

@app.get("/plugins")
async def list_plugins():
    return {
        "loaded": plugin_loader.get_loaded_plugins(),
        # In a real scenario, we'd also list available but unloaded plugins
    }

@app.get("/plugins/{plugin_id}")
async def get_plugin(plugin_id: str):
    plugins = plugin_loader.get_loaded_plugins()
    for p in plugins:
        if p["plugin_id"] == plugin_id:
            return p
    raise HTTPException(status_code=404, detail="Plugin not found")

@app.post("/plugins/{plugin_id}/reload")
async def reload_plugin(plugin_id: str):
    success = await plugin_loader.reload_plugin(plugin_id)
    if success:
        return {"status": "reloaded", "plugin_id": plugin_id}
    raise HTTPException(status_code=500, detail="Failed to reload plugin")

@app.get("/state")
async def get_state(plugin_id: str, key: str):
    val = await state_manager.get(plugin_id, key)
    if val is None:
         raise HTTPException(status_code=404, detail="State not found")
    return {"value": val}

@app.get("/events")
async def get_events():
    return event_bus.get_history()

@app.post("/commands/execute")
async def execute_command(command: Dict[str, Any]):
    """
    Executes a command via the command router.
    Payload should include 'action' and any necessary arguments.
    """
    if "action" not in command:
        raise HTTPException(status_code=400, detail="Missing 'action' field in command")

    action_string = command["action"]

    # Try to route the command
    try:
        # The frontend sends "action": "category.action.target" or similar
        # But the CommandRouter expects 'command' string (e.g. 'pdf.open') and 'args'
        # The router registers commands like 'pdf.open.file' in some places, or 'category.action' in others.
        # Based on core/command_router/router.py, it takes a full string key.

        # Remove 'action' from args to pass to the handler
        args = command.copy()
        del args["action"]

        # In the router.py read earlier: execute(self, command: str, args: Dict)
        result = await command_router.execute(action_string, args)
        return {"status": "success", "result": result}

    except ValueError as e:
        # Command not found
         raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Command execution failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# --- WebSocket ---

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    # Define a callback that pushes events to this websocket
    async def ws_push(event: Event):
        try:
            payload = {
                "name": event.name,
                "data": event.data,
                "source": event.source,
                "timestamp": event.timestamp,
                "priority": event.priority.name
            }
            await websocket.send_json(payload)
        except Exception:
             # If sending fails, we assume connection dropped, but the loop below handles disconnects better
             pass

    # Subscribe to all events
    event_bus.subscribe("*", ws_push)

    try:
        while True:
            # Keep connection open, maybe handle incoming messages later
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    # Note: We aren't unsubscribing here easily without keeping a reference to the 'sub' object
    # In a production app, we would manage subscription IDs to unsubscribe on disconnect.

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
