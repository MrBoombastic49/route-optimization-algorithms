"""Synthetic road network used by every algorithm in the comparison."""

from __future__ import annotations

from dataclasses import dataclass
from math import dist

Graph = dict[str, dict[str, float]]
Position = tuple[float, float]


@dataclass(frozen=True)
class RoadNetwork:
    graph: Graph
    positions: dict[str, Position]
    source: str
    target: str


def _undirected_graph(edges: list[tuple[str, str, float]]) -> Graph:
    graph: Graph = {}
    for origin, destination, weight in edges:
        if weight < 0:
            raise ValueError("Road weights must be non-negative")
        graph.setdefault(origin, {})[destination] = float(weight)
        graph.setdefault(destination, {})[origin] = float(weight)
    return graph


def build_demo_network() -> RoadNetwork:
    """Return a fictional network with geometric, non-negative edge costs.

    The expensive A-E-J shortcut has the fewest hops. The lower-cost route has
    more hops, making the distinction between BFS and weighted algorithms clear.
    """

    positions: dict[str, Position] = {
        "A": (0.0, 0.0),
        "B": (1.0, 1.0),
        "C": (1.0, -1.0),
        "D": (2.0, 1.2),
        "E": (2.0, 0.0),
        "F": (2.0, -1.2),
        "G": (3.0, 1.0),
        "H": (3.0, 0.3),
        "I": (3.0, -1.0),
        "J": (4.0, 0.0),
    }
    edges = [
        ("A", "B", 1.50),
        ("A", "C", 1.45),
        ("A", "E", 4.80),
        ("B", "D", 1.10),
        ("B", "E", 1.60),
        ("C", "E", 1.45),
        ("C", "F", 1.10),
        ("D", "G", 1.30),
        ("E", "G", 1.50),
        ("E", "H", 1.10),
        ("E", "I", 1.50),
        ("E", "J", 4.00),
        ("F", "I", 1.30),
        ("G", "J", 1.50),
        ("H", "J", 1.10),
        ("I", "J", 1.50),
    ]
    graph = _undirected_graph(edges)

    for origin, neighbors in graph.items():
        for destination, weight in neighbors.items():
            if weight + 1e-12 < dist(positions[origin], positions[destination]):
                raise ValueError("Edge cost cannot be shorter than straight-line distance")

    return RoadNetwork(graph=graph, positions=positions, source="A", target="J")
