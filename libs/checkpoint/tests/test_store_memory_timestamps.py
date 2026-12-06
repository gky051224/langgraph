from datetime import UTC, datetime
from unittest.mock import Mock

import pytest

from langgraph.store import memory
from langgraph.store.memory import InMemoryStore


def test_in_memory_store_preserves_created_at_on_overwrite(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    updated_at = datetime(2026, 1, 2, tzinfo=UTC)
    recreated_at = datetime(2026, 1, 3, tzinfo=UTC)
    clock = Mock()
    clock.now.return_value = created_at
    monkeypatch.setattr(memory, "datetime", clock)

    store = InMemoryStore()
    namespace = ("records",)
    store.put(namespace, "record", {"version": 1})
    initial = store.get(namespace, "record")
    assert initial is not None
    assert initial.created_at == initial.updated_at == created_at

    clock.now.return_value = updated_at
    store.put(namespace, "record", {"version": 2})
    updated = store.get(namespace, "record")
    assert updated is not None
    assert updated.value == {"version": 2}
    assert updated.created_at == created_at
    assert updated.updated_at == updated_at

    store.delete(namespace, "record")
    clock.now.return_value = recreated_at
    store.put(namespace, "record", {"version": 3})
    recreated = store.get(namespace, "record")
    assert recreated is not None
    assert recreated.created_at == recreated.updated_at == recreated_at
