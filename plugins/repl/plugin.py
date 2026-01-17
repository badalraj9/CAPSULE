from typing import Dict, Any
from plugins.base_plugin import BasePlugin
from core.state_manager import state_manager
from core.event_bus import event_bus

class ReplPlugin(BasePlugin):
    async def initialize(self, context: Dict[str, Any]):
        self.log("Initializing REPL")
        self.register_command("repl.eval", self.eval_command)

    async def cleanup(self):
        self.log("Cleaning up REPL")

    async def eval_command(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate a debug command.
        Args:
            expression: str (e.g., "state.get('pdf_viewer', 'page_count')")
        """
        expr = args.get("expression")
        if not expr:
            return {"error": "No expression provided"}

        # RESTRICTED EVAL for Phase 4 Debugging
        # We allow access to specific core components only.
        context = {
            "state": state_manager,
            "events": event_bus,
            # 'self' allows checking plugin internal state? No, isolation.
        }

        try:
            # Dangerous in prod, helpful in dev.
            # In real implementation, this would be a DSL parser, not python eval.
            # For Phase 4 Prototype: Restricted eval is acceptable if sandboxed, but python eval is hard to sandbox.
            # We will implement a "Command Interpreter" instead of raw eval for safety.

            # Simple Interpreter
            if expr.startswith("state.get"):
                # parse state.get('p', 'k')
                parts = expr.replace("state.get(", "").replace(")", "").split(",")
                p_id = parts[0].strip().strip("'").strip('"')
                key = parts[1].strip().strip("'").strip('"')
                val = await state_manager.get(p_id, key)
                return {"result": val}

            elif expr == "events.history":
                hist = event_bus.get_history()
                return {"result": [str(e) for e in hist]}

            return {"error": "Unknown command. Supported: state.get(p,k), events.history"}

        except Exception as e:
            return {"error": str(e)}
