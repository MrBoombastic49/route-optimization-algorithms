"""Reference implementations of shortest-path algorithms."""

from __future__ import annotations

from collections import deque
from heapq import heappop, heappush
from math import dist, inf
from typing import Callable

from .network import Graph, Position

PathResult = tuple[list[str], float]


def path_cost(graph: Graph, path: list[str]) -> float:
    return sum(graph[origin][destination] for origin, destination in zip(path, path[1:]))


def _reconstruct(predecessor: dict[str, str | None], source: str, target: str) -> list[str]:
    if target != source and predecessor[target] is None:
        raise ValueError(f"No path from {source} to {target}")
    path = [target]
    while path[-1] != source:
        parent = predecessor[path[-1]]
        if parent is None:
            raise ValueError(f"No path from {source} to {target}")
        path.append(parent)
    return list(reversed(path))


def dijkstra(graph: Graph, source: str, target: str) -> PathResult:
    distances = {node: inf for node in graph}
    predecessor: dict[str, str | None] = {node: None for node in graph}
    distances[source] = 0.0
    queue: list[tuple[float, str]] = [(0.0, source)]

    while queue:
        current_distance, node = heappop(queue)
        if current_distance > distances[node]:
            continue
        if node == target:
            break
        for neighbor, weight in graph[node].items():
            candidate = current_distance + weight
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                predecessor[neighbor] = node
                heappush(queue, (candidate, neighbor))

    path = _reconstruct(predecessor, source, target)
    return path, distances[target]


def astar(
    graph: Graph,
    positions: dict[str, Position],
    source: str,
    target: str,
) -> PathResult:
    heuristic: Callable[[str], float] = lambda node: dist(positions[node], positions[target])
    costs = {node: inf for node in graph}
    predecessor: dict[str, str | None] = {node: None for node in graph}
    costs[source] = 0.0
    queue: list[tuple[float, float, str]] = [(heuristic(source), 0.0, source)]

    while queue:
        _, current_cost, node = heappop(queue)
        if current_cost > costs[node]:
            continue
        if node == target:
            break
        for neighbor, weight in graph[node].items():
            candidate = current_cost + weight
            if candidate < costs[neighbor]:
                costs[neighbor] = candidate
                predecessor[neighbor] = node
                heappush(queue, (candidate + heuristic(neighbor), candidate, neighbor))

    path = _reconstruct(predecessor, source, target)
    return path, costs[target]


def spfa(graph: Graph, source: str, target: str) -> PathResult:
    distances = {node: inf for node in graph}
    predecessor: dict[str, str | None] = {node: None for node in graph}
    in_queue = {node: False for node in graph}
    relaxations = {node: 0 for node in graph}
    distances[source] = 0.0
    queue = deque([source])
    in_queue[source] = True

    while queue:
        node = queue.popleft()
        in_queue[node] = False
        for neighbor, weight in graph[node].items():
            candidate = distances[node] + weight
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                predecessor[neighbor] = node
                if not in_queue[neighbor]:
                    queue.append(neighbor)
                    in_queue[neighbor] = True
                    relaxations[neighbor] += 1
                    if relaxations[neighbor] > len(graph):
                        raise ValueError("Negative cycle detected")

    path = _reconstruct(predecessor, source, target)
    return path, distances[target]


def floyd_warshall(graph: Graph, source: str, target: str) -> PathResult:
    nodes = list(graph)
    distances = {u: {v: inf for v in nodes} for u in nodes}
    next_node: dict[str, dict[str, str | None]] = {
        u: {v: None for v in nodes} for u in nodes
    }
    for node in nodes:
        distances[node][node] = 0.0
        next_node[node][node] = node
    for origin, neighbors in graph.items():
        for destination, weight in neighbors.items():
            if weight < distances[origin][destination]:
                distances[origin][destination] = weight
                next_node[origin][destination] = destination

    for middle in nodes:
        for origin in nodes:
            for destination in nodes:
                candidate = distances[origin][middle] + distances[middle][destination]
                if candidate < distances[origin][destination]:
                    distances[origin][destination] = candidate
                    next_node[origin][destination] = next_node[origin][middle]

    if next_node[source][target] is None:
        raise ValueError(f"No path from {source} to {target}")
    path = [source]
    while path[-1] != target:
        successor = next_node[path[-1]][target]
        if successor is None:
            raise ValueError(f"No path from {source} to {target}")
        path.append(successor)
    return path, distances[source][target]


def bfs_min_hops(graph: Graph, source: str, target: str) -> PathResult:
    """Minimize edge count, then report the weighted cost of that path."""

    predecessor: dict[str, str | None] = {node: None for node in graph}
    visited = {source}
    queue = deque([source])
    while queue:
        node = queue.popleft()
        if node == target:
            break
        for neighbor in graph[node]:
            if neighbor not in visited:
                visited.add(neighbor)
                predecessor[neighbor] = node
                queue.append(neighbor)
    path = _reconstruct(predecessor, source, target)
    return path, path_cost(graph, path)

