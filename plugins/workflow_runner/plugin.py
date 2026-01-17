from typing import Dict, Any, List
from plugins.base_plugin import BasePlugin
from core.command_router import command_router

class WorkflowPlugin(BasePlugin):
    async def initialize(self, context: Dict[str, Any]):
        self.log("Initializing Workflow Runner")
        self.register_command("workflow.run", self.run_workflow)

    async def cleanup(self):
        self.log("Cleaning up Workflow Runner")

    async def run_workflow(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run a sequence of commands.
        Args:
            steps: List[Dict]
              - command: str
              - args: Dict (can use template strings like "$prev.output")
        """
        steps = args.get("steps", [])
        results = []
        last_result = None

        for i, step in enumerate(steps):
            cmd = step.get("command")
            cmd_args = step.get("args", {})

            # Simple context injection (Phase 4 Lite)
            # If an arg is "$prev", replace it with last_result
            processed_args = {}
            for k, v in cmd_args.items():
                if v == "$prev" and last_result is not None:
                    processed_args[k] = last_result
                elif isinstance(v, str) and v.startswith("$prev.") and last_result:
                    # e.g., $prev.path -> last_result["path"]
                    key_lookup = v.split(".")[1]
                    processed_args[k] = last_result.get(key_lookup)
                else:
                    processed_args[k] = v

            self.log(f"Step {i+1}: Executing {cmd}")
            try:
                result = await command_router.execute(cmd, processed_args)
                last_result = result
                results.append({"step": i, "command": cmd, "result": result, "status": "success"})
            except Exception as e:
                self.log(f"Step {i+1} failed: {e}", "ERROR")
                results.append({"step": i, "command": cmd, "error": str(e), "status": "failed"})
                # Fail fast?
                if step.get("fail_fast", True):
                    break

        return {"status": "completed", "steps": results}
