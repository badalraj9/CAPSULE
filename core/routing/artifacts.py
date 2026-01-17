from typing import Dict, Any, Optional
from dataclasses import dataclass, field
import uuid
import datetime

@dataclass(frozen=True)
class Artifact:
    """
    Immutable typed data container.
    """
    id: str
    type: str # e.g., "text.plain", "blob.binary"
    data_ref: str # Reference key to BufferManager
    source_plugin: str
    created_at: str = field(default_factory=lambda: datetime.datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def schema_version(self) -> str:
        return self.metadata.get("schema", "1.0")

class ArtifactRegistry:
    def __init__(self):
        self._artifacts: Dict[str, Artifact] = {}

    def register(self, artifact: Artifact):
        if artifact.id in self._artifacts:
            raise ValueError(f"Artifact {artifact.id} already registered")
        self._artifacts[artifact.id] = artifact

    def get(self, artifact_id: str) -> Optional[Artifact]:
        return self._artifacts.get(artifact_id)

    def list_by_type(self, type_prefix: str) -> Dict[str, Artifact]:
        return {
            aid: art for aid, art in self._artifacts.items()
            if art.type.startswith(type_prefix)
        }

artifact_registry = ArtifactRegistry()
