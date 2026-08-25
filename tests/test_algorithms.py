from __future__ import annotations

import pytest

from route_optimization.algorithms import (
    astar,
    bfs_min_hops,
    dijkstra,
    floyd_warshall,
    path_cost,
    spfa,
)
from route_optimization.network import build_demo_network


def test_weighted_algorithms_agree_on_same_graph() -> None:
    network = build_demo_network()
    results = [
        dijkstra(network.graph, network.source, network.target),
        astar(network.graph, network.positions, network.source, network.target),
        spfa(network.graph, network.source, network.target),
        floyd_warshall(network.graph, network.source, network.target),
    ]
    costs = [result[1] for result in results]
    assert costs == pytest.approx([5.1, 5.1, 5.1, 5.1])
    for path, cost in results:
        assert path_cost(network.graph, path) == pytest.approx(cost)


def test_bfs_minimizes_hops_not_weighted_cost() -> None:
    network = build_demo_network()
    weighted_path, weighted_cost = dijkstra(network.graph, network.source, network.target)
    bfs_path, bfs_cost = bfs_min_hops(network.graph, network.source, network.target)
    assert bfs_path == ["A", "E", "J"]
    assert len(bfs_path) < len(weighted_path)
    assert bfs_cost == pytest.approx(8.8)
    assert bfs_cost > weighted_cost


def test_network_contains_no_personal_locations() -> None:
    network = build_demo_network()
    assert set(network.graph) == set("ABCDEFGHIJ")
    assert network.source == "A"
    assert network.target == "J"

