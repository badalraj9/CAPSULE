from typing import Dict, List, Set, Tuple, Any
from dataclasses import dataclass, field

@dataclass
class PluginContract:
    plugin_id: str
    consumes: List[str] # Artifact types
    produces: List[str] # Artifact types
    cost: Dict[str, Any] = field(default_factory=dict) # e.g. {"time": "low"}

class CapabilityGraph:
    def __init__(self):
        self._contracts: Dict[str, PluginContract] = {}
        self._adjacency: Dict[str, List[str]] = {} # InputType -> List[PluginID]

    def register_contract(self, contract: PluginContract):
        self._contracts[contract.plugin_id] = contract
        for input_type in contract.consumes:
            if input_type not in self._adjacency:
                self._adjacency[input_type] = []
            self._adjacency[input_type].append(contract.plugin_id)

    def find_producers(self, output_type: str) -> List[str]:
        """Find plugins that produce a specific type."""
        return [
            pid for pid, c in self._contracts.items()
            if output_type in c.produces
        ]

    def find_consumers(self, input_type: str) -> List[str]:
        """Find plugins that consume a specific type."""
        return self._adjacency.get(input_type, [])

    def get_contract(self, plugin_id: str) -> PluginContract:
        return self._contracts.get(plugin_id)

capability_graph = CapabilityGraph()
