from typing import List, Optional, Dict, Any, Callable, Awaitable
from dataclasses import dataclass
import uuid

from .artifacts import Artifact, artifact_registry
from .buffers import buffer_manager
from .graph import capability_graph, PluginContract
from core.error_handler import get_logger

logger = get_logger("intent_resolver")

@dataclass
class Intent:
    name: str # e.g. "analyze"
    input_artifact: Artifact
    goal_type: str # e.g. "summary.text"

@dataclass
class RouteStep:
    plugin_id: str
    input_type: str
    output_type: str

@dataclass
class Route:
    id: str
    steps: List[RouteStep]
    estimated_cost: float = 0.0

class IntentResolver:
    def resolve(self, intent: Intent) -> Optional[Route]:
        """
        Find a path of plugins to transform input -> goal.
        Uses BFS.
        """
        start_type = intent.input_artifact.type
        goal_type = intent.goal_type

        # Queue: (current_type, path_of_steps)
        queue = [(start_type, [])]
        visited = {start_type}

        while queue:
            current_type, path = queue.pop(0)

            if current_type == goal_type:
                return Route(id=str(uuid.uuid4()), steps=path)

            # Find plugins that consume current_type
            consumers = capability_graph.find_consumers(current_type)
            for plugin_id in consumers:
                contract = capability_graph.get_contract(plugin_id)

                # For each output this plugin produces
                for output_type in contract.produces:
                    if output_type not in visited:
                        new_step = RouteStep(plugin_id, current_type, output_type)
                        new_path = path + [new_step]

                        if output_type == goal_type:
                            return Route(id=str(uuid.uuid4()), steps=new_path)

                        visited.add(output_type)
                        queue.append((output_type, new_path))

        return None

class ExecutionCoordinator:
    def __init__(self):
        # In a real implementation, we need a way to invoke plugins via contracts.
        # For Phase 5 prototype, we allow registering "executors" manually or via Command Router.
        # Ideally, PluginContract should include an execution method reference or command name.
        self._executors: Dict[str, Callable[[Artifact], Awaitable[Artifact]]] = {}

    def register_executor(self, plugin_id: str, func: Callable[[Artifact], Awaitable[Artifact]]):
        self._executors[plugin_id] = func

    async def execute_route(self, route: Route, initial_artifact: Artifact) -> Artifact:
        current_artifact = initial_artifact

        logger.info(f"Executing route {route.id} with {len(route.steps)} steps")

        for step in route.steps:
            logger.info(f"Step: {step.plugin_id} ({step.input_type} -> {step.output_type})")

            executor = self._executors.get(step.plugin_id)
            if not executor:
                raise RuntimeError(f"No executor for plugin {step.plugin_id}")

            # Execute
            # The executor is responsible for creating the new artifact and storing data in buffer
            new_artifact = await executor(current_artifact)

            if new_artifact.type != step.output_type:
                logger.warning(f"Plugin {step.plugin_id} produced {new_artifact.type}, expected {step.output_type}")

            current_artifact = new_artifact

        return current_artifact

intent_resolver = IntentResolver()
execution_coordinator = ExecutionCoordinator()
