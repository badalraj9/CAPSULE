import os
import json
import importlib.util
import sys
import asyncio
import subprocess
from typing import Dict, Any, List, Optional, Type
from pathlib import Path
from datetime import datetime

from core.config import settings
from core.error_handler import get_logger
from core.capability_checker import capability_checker
from plugins.base_plugin import BasePlugin
from storage.database import db

logger = get_logger("plugin_loader")

class PluginLoader:
    def __init__(self):
        self.plugins_dir = settings.PLUGINS_DIR
        self._loaded_plugins: Dict[str, BasePlugin] = {}
        self._available_plugins: Dict[str, Dict[str, Any]] = {} # id -> manifest

    async def discover_plugins(self):
        """Scan plugins directory for manifests."""
        logger.info(f"Scanning plugins in {self.plugins_dir}")
        if not self.plugins_dir.exists():
            logger.warning("Plugins directory does not exist.")
            return

        for plugin_dir in self.plugins_dir.iterdir():
            if plugin_dir.is_dir():
                manifest_path = plugin_dir / "manifest.json"
                if manifest_path.exists():
                    try:
                        with open(manifest_path, "r") as f:
                            manifest = json.load(f)

                        # Basic validation
                        if "plugin_id" not in manifest or "entry_point" not in manifest:
                            logger.warning(f"Invalid manifest in {plugin_dir.name}")
                            continue

                        manifest["_path"] = str(plugin_dir)
                        self._available_plugins[manifest["plugin_id"]] = manifest
                        logger.debug(f"Discovered plugin: {manifest['plugin_id']}")

                    except Exception as e:
                        logger.error(f"Error reading manifest in {plugin_dir.name}: {e}")

    async def load_all(self):
        """Load all discovered plugins (respecting dependencies - TODO for Phase 2)."""
        # Simple loading for Phase 1
        for plugin_id in self._available_plugins:
            await self.load_plugin(plugin_id)

    async def _install_dependencies(self, plugin_path: Path):
        """Install dependencies from requirements.txt."""
        req_file = plugin_path / "requirements.txt"
        if req_file.exists():
            logger.info(f"Installing dependencies for plugin in {plugin_path}")
            try:
                # Use sys.executable to ensure we use the same python env
                cmd = [sys.executable, "-m", "pip", "install", "-r", str(req_file)]

                # Async subprocess execution
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                stdout, stderr = await process.communicate()

                if process.returncode != 0:
                    logger.error(f"Dependency installation failed: {stderr.decode()}")
                    raise RuntimeError(f"Pip install failed: {stderr.decode()}")

                logger.info("Dependencies installed successfully.")
            except Exception as e:
                logger.error(f"Failed to install dependencies: {e}")
                raise

    async def load_plugin(self, plugin_id: str) -> bool:
        """Load a specific plugin."""
        if plugin_id in self._loaded_plugins:
            logger.warning(f"Plugin {plugin_id} already loaded.")
            return True

        if plugin_id not in self._available_plugins:
            logger.error(f"Plugin {plugin_id} not found.")
            return False

        manifest = self._available_plugins[plugin_id]

        # 1. Capability Check
        cap_result = capability_checker.check(manifest.get("requirements", {}))
        if not cap_result["can_load"]:
            logger.error(f"Cannot load {plugin_id}: {cap_result['errors']}")
            await self._record_failure(plugin_id, str(cap_result['errors']))
            return False

        plugin_path = None
        try:
            # 2. Install Dependencies
            plugin_path_temp = Path(manifest["_path"])
            await self._install_dependencies(plugin_path_temp)

            # 3. Import Module
            entry_point = manifest["entry_point"] # e.g., "plugin.HelloWorldPlugin"
            module_name, class_name = entry_point.rsplit(".", 1)

            # Add plugin dir to sys.path temporarily to allow relative imports inside plugin
            plugin_path = Path(manifest["_path"])
            sys.path.insert(0, str(plugin_path))

            # Import logic
            # Assuming file structure: plugins/my_plugin/plugin.py
            # module_name would be "plugin"

            spec = importlib.util.spec_from_file_location(
                f"plugins.{plugin_id}.{module_name}",
                plugin_path / f"{module_name}.py"
            )
            module = importlib.util.module_from_spec(spec)
            sys.modules[f"plugins.{plugin_id}"] = module
            spec.loader.exec_module(module)

            # 3. Instantiate Class
            plugin_class = getattr(module, class_name)
            plugin_instance: BasePlugin = plugin_class(manifest)

            # 4. Initialize
            await plugin_instance.initialize(context={})

            self._loaded_plugins[plugin_id] = plugin_instance

            # 5. Update DB
            await db.execute(
                "INSERT INTO plugins (plugin_id, version, status, load_time, load_count) VALUES (?, ?, ?, ?, 1) "
                "ON CONFLICT(plugin_id) DO UPDATE SET status=?, load_time=?, load_count=load_count+1, error_msg=NULL",
                (plugin_id, manifest["version"], "active", datetime.now(), "active", datetime.now())
            )

            logger.info(f"Plugin {plugin_id} loaded successfully.")
            return True

        except Exception as e:
            logger.error(f"Failed to load {plugin_id}: {e}")
            await self._record_failure(plugin_id, str(e))
            return False
        finally:
             if plugin_path and str(plugin_path) in sys.path:
                 sys.path.remove(str(plugin_path))

    async def _record_failure(self, plugin_id: str, error: str):
         await db.execute(
            "INSERT INTO plugins (plugin_id, version, status, error_msg, last_error) VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT(plugin_id) DO UPDATE SET status=?, error_msg=?, last_error=?",
            (plugin_id, "unknown", "failed", error, error, "failed", error, error)
        )

    async def unload_plugin(self, plugin_id: str):
        """Unload a plugin."""
        if plugin_id in self._loaded_plugins:
            try:
                await self._loaded_plugins[plugin_id].cleanup()
                del self._loaded_plugins[plugin_id]
                await db.execute("UPDATE plugins SET status='inactive' WHERE plugin_id=?", (plugin_id,))
                logger.info(f"Plugin {plugin_id} unloaded.")
            except Exception as e:
                logger.error(f"Error unloading {plugin_id}: {e}")

    async def reload_plugin(self, plugin_id: str) -> bool:
        """Hot reload a plugin."""
        await self.unload_plugin(plugin_id)
        # Re-discover to get updates
        await self.discover_plugins()
        return await self.load_plugin(plugin_id)

    def get_loaded_plugins(self) -> List[Dict[str, Any]]:
        return [p.manifest for p in self._loaded_plugins.values()]

plugin_loader = PluginLoader()
