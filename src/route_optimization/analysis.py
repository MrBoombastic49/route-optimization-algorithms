"""Run the comparison and export reproducible tables and figures."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from time import perf_counter_ns

import matplotlib.pyplot as plt

from .algorithms import astar, bfs_min_hops, dijkstra, floyd_warshall, spfa
from .network import RoadNetwork, build_demo_network


def compare(network: RoadNetwork, repetitions: int = 2_000) -> list[dict[str, object]]:
    calls = {
        "Dijkstra": lambda: dijkstra(network.graph, network.source, network.target),
        "A*": lambda: astar(network.graph, network.positions, network.source, network.target),
        "SPFA": lambda: spfa(network.graph, network.source, network.target),
        "Floyd-Warshall": lambda: floyd_warshall(network.graph, network.source, network.target),
        "BFS (minimum hops)": lambda: bfs_min_hops(
            network.graph, network.source, network.target
        ),
    }
    rows: list[dict[str, object]] = []
    for algorithm, call in calls.items():
        path, cost = call()
        started = perf_counter_ns()
        for _ in range(repetitions):
            call()
        elapsed = perf_counter_ns() - started
        rows.append(
            {
                "algorithm": algorithm,
                "objective": "minimum hops" if algorithm.startswith("BFS") else "minimum weight",
                "path": " -> ".join(path),
                "hops": len(path) - 1,
                "weighted_cost": round(cost, 3),
                "mean_runtime_us": round(elapsed / repetitions / 1_000, 3),
            }
        )
    return rows


def _edges(network: RoadNetwork) -> list[tuple[str, str, float]]:
    seen: set[tuple[str, str]] = set()
    result = []
    for origin, neighbors in network.graph.items():
        for destination, weight in neighbors.items():
            edge = tuple(sorted((origin, destination)))
            if edge not in seen:
                seen.add(edge)
                result.append((origin, destination, weight))
    return result


def plot_network(network: RoadNetwork, rows: list[dict[str, object]], output: Path) -> None:
    fig, ax = plt.subplots(figsize=(10, 6))
    for origin, destination, weight in _edges(network):
        x = [network.positions[origin][0], network.positions[destination][0]]
        y = [network.positions[origin][1], network.positions[destination][1]]
        ax.plot(x, y, color="#cbd5e1", linewidth=1.5, zorder=1)
        ax.text(sum(x) / 2, sum(y) / 2, f"{weight:g}", color="#64748b", fontsize=8)

    styles = {
        "Dijkstra": ("#dc2626", "-", 3.8),
        "A*": ("#16a34a", "--", 2.6),
        "BFS (minimum hops)": ("#2563eb", ":", 3.0),
    }
    for row in rows:
        if row["algorithm"] not in styles:
            continue
        color, line_style, width = styles[str(row["algorithm"])]
        path = str(row["path"]).split(" -> ")
        for origin, destination in zip(path, path[1:]):
            x = [network.positions[origin][0], network.positions[destination][0]]
            y = [network.positions[origin][1], network.positions[destination][1]]
            ax.plot(x, y, color=color, linestyle=line_style, linewidth=width, zorder=3)

    for node, (x, y) in network.positions.items():
        ax.scatter(x, y, s=520, color="#0f172a", edgecolor="white", linewidth=2, zorder=4)
        ax.text(x, y, node, color="white", ha="center", va="center", weight="bold", zorder=5)

    ax.plot([], [], color="#dc2626", linewidth=3.8, label="Dijkstra / SPFA / Floyd-Warshall")
    ax.plot([], [], color="#16a34a", linestyle="--", linewidth=2.6, label="A*")
    ax.plot([], [], color="#2563eb", linestyle=":", linewidth=3.0, label="BFS: minimum hops")
    ax.set_title("One network, two objectives: minimum weight vs. minimum hops", weight="bold")
    ax.set_xlabel("Synthetic x-coordinate")
    ax.set_ylabel("Synthetic y-coordinate")
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.12),
        frameon=False,
        ncol=2,
    )
    ax.grid(alpha=0.15)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(output, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_costs(rows: list[dict[str, object]], output: Path) -> None:
    labels = [str(row["algorithm"]) for row in rows]
    costs = [float(row["weighted_cost"]) for row in rows]
    colors = ["#2563eb" if label.startswith("BFS") else "#16a34a" for label in labels]
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(labels, costs, color=colors)
    ax.bar_label(bars, fmt="%.2f", padding=4)
    ax.set_xlim(0, max(costs) * 1.18)
    ax.set_xlabel("Total weighted cost")
    ax.set_title("Weighted algorithms agree; BFS optimizes a different objective", weight="bold")
    ax.grid(axis="x", alpha=0.2)
    fig.tight_layout()
    fig.savefig(output, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"))
    parser.add_argument("--repetitions", type=int, default=2_000)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    network = build_demo_network()
    rows = compare(network, repetitions=args.repetitions)
    with (args.output_dir / "algorithm_comparison.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    plot_network(network, rows, args.output_dir / "route_comparison.png")
    plot_costs(rows, args.output_dir / "weighted_costs.png")

    for row in rows:
        print(
            f"{row['algorithm']:<20} cost={row['weighted_cost']:<5} "
            f"hops={row['hops']} path={row['path']}"
        )


if __name__ == "__main__":
    main()
