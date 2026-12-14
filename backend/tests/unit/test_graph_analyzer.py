"""Unit tests: NetworkX graph builder."""

import pytest

from backend.app.services.graph_analyzer import build_graph, graph_from_json, graph_to_json


@pytest.mark.unit
@pytest.mark.backend
def test_graph_builder_paths_and_disclaimer() -> None:
    graph = build_graph(
        [
            {
                "id": 1,
                "ip_address": "192.168.1.10",
                "hostname": "web",
                "services": [{"port": 23, "protocol": "tcp", "state": "open"}],
            },
            {
                "id": 2,
                "ip_address": "192.168.1.20",
                "hostname": "db",
                "services": [{"port": 3306, "protocol": "tcp", "state": "open"}],
            },
        ]
    )
    assert any(n.id == "attacker" for n in graph.nodes)
    assert len(graph.paths) >= 1
    assert "not proof" in graph.disclaimer.lower() or "not" in graph.disclaimer.lower()
    assert any("same /24" in e.label for e in graph.edges)


@pytest.mark.unit
@pytest.mark.backend
def test_graph_json_roundtrip() -> None:
    graph = build_graph(
        [
            {
                "id": 1,
                "ip_address": "10.0.0.1",
                "hostname": None,
                "services": [{"port": 445, "protocol": "tcp", "state": "open"}],
            }
        ]
    )
    raw = graph_to_json(graph)
    restored = graph_from_json(raw)
    assert len(restored.nodes) == len(graph.nodes)
    assert len(restored.edges) == len(graph.edges)
