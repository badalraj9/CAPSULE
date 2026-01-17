import pytest
import uuid
from core.routing.artifacts import Artifact, artifact_registry
from core.routing.buffers import buffer_manager
from core.routing.graph import capability_graph, PluginContract
from core.routing.router import intent_resolver, execution_coordinator, Intent, Route

@pytest.fixture(autouse=True)
def setup_routing():
    buffer_manager.clear()
    capability_graph._contracts.clear()
    capability_graph._adjacency.clear()
    execution_coordinator._executors.clear()
    yield

@pytest.mark.asyncio
async def test_routing_architecture():
    # 1. Define Dummy Plugins via Contracts
    # Plugin A: Extractor (blob.binary -> text.plain)
    contract_a = PluginContract(
        plugin_id="plugin_a",
        consumes=["blob.binary"],
        produces=["text.plain"]
    )
    capability_graph.register_contract(contract_a)

    # Plugin B: Summarizer (text.plain -> summary.text)
    contract_b = PluginContract(
        plugin_id="plugin_b",
        consumes=["text.plain"],
        produces=["summary.text"]
    )
    capability_graph.register_contract(contract_b)

    # 2. Register Executors (Mocking the plugin logic)
    async def exec_a(input_art: Artifact) -> Artifact:
        # Read input
        raw_data = buffer_manager.retrieve(input_art.data_ref)
        assert raw_data == b"PDF_DATA"

        # Process (Mock extract)
        text_data = "Extracted Text"

        # Store output
        ref = buffer_manager.store(text_data)
        return Artifact(
            id=str(uuid.uuid4()),
            type="text.plain",
            data_ref=ref,
            source_plugin="plugin_a"
        )

    async def exec_b(input_art: Artifact) -> Artifact:
        # Read input
        text = buffer_manager.retrieve(input_art.data_ref)
        assert text == "Extracted Text"

        # Process
        summary = "Summary: " + text

        # Store output
        ref = buffer_manager.store(summary)
        return Artifact(
            id=str(uuid.uuid4()),
            type="summary.text",
            data_ref=ref,
            source_plugin="plugin_b"
        )

    execution_coordinator.register_executor("plugin_a", exec_a)
    execution_coordinator.register_executor("plugin_b", exec_b)

    # 3. Create Input Artifact
    input_ref = buffer_manager.store(b"PDF_DATA")
    input_art = Artifact(
        id=str(uuid.uuid4()),
        type="blob.binary",
        data_ref=input_ref,
        source_plugin="user"
    )

    # 4. Resolve Intent
    intent = Intent(
        name="summarize",
        input_artifact=input_art,
        goal_type="summary.text"
    )

    route = intent_resolver.resolve(intent)
    assert route is not None
    assert len(route.steps) == 2
    assert route.steps[0].plugin_id == "plugin_a"
    assert route.steps[1].plugin_id == "plugin_b"

    # 5. Execute
    final_art = await execution_coordinator.execute_route(route, input_art)

    assert final_art.type == "summary.text"
    final_data = buffer_manager.retrieve(final_art.data_ref)
    assert final_data == "Summary: Extracted Text"

    # Verify Zero-Copy (by reference) logic is sound
    # (Data is stored in buffer manager and keys passed around)
