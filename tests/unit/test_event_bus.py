import pytest
from core.event_bus import event_bus, EventPriority

@pytest.mark.asyncio
async def test_event_bus_subscription_and_emission():
    received = []
    async def handler(event):
        received.append(event)

    event_bus.subscribe("test.event", handler)
    await event_bus.emit("test.event", {"foo": "bar"}, "test")

    assert len(received) == 1
    assert received[0].data["foo"] == "bar"
    assert received[0].source == "test"

@pytest.mark.asyncio
async def test_wildcard_subscription():
    received = []
    async def handler(event):
        received.append(event)

    event_bus.subscribe("file.*", handler)
    await event_bus.emit("file.open", {}, "test")
    await event_bus.emit("file.close", {}, "test")
    await event_bus.emit("other.event", {}, "test")

    assert len(received) == 2

@pytest.mark.asyncio
async def test_event_history():
    event_bus.clear_history()
    await event_bus.emit("h1", {}, "t")
    await event_bus.emit("h2", {}, "t")

    hist = event_bus.get_history()
    assert len(hist) == 2
    assert hist[0].name == "h1"

@pytest.mark.asyncio
async def test_fault_isolation():
    async def bad_handler(event):
        raise ValueError("Boom")

    received = []
    async def good_handler(event):
        received.append(event)

    event_bus.subscribe("test.crash", bad_handler)
    event_bus.subscribe("test.crash", good_handler)

    # Should not raise
    await event_bus.emit("test.crash", {}, "t")

    assert len(received) == 1
