# Route Optimization Algorithms

A reproducible comparison of **Dijkstra, A\*, SPFA, Floyd-Warshall, and BFS** on one shared weighted graph. The project separates two questions that are often mixed together:

- Which route has the lowest total travel cost?
- Which route uses the fewest road segments?

![Route comparison](outputs/route_comparison.png)

## Main result

Dijkstra, A\*, SPFA, and Floyd-Warshall all return a minimum weighted cost of **5.10** on the same network. BFS returns a two-edge route with cost **8.80** because BFS minimizes hops, not weighted distance.

| Algorithm | Objective | Weighted cost | Hops |
|---|---|---:|---:|
| Dijkstra | Minimum weight | 5.10 | 4 |
| A\* | Minimum weight | 5.10 | 4 |
| SPFA | Minimum weight | 5.10 | 4 |
| Floyd-Warshall | Minimum weight | 5.10 | 4 |
| BFS | Minimum hops | 8.80 | 2 |

This is the methodological correction at the center of the project: algorithms are compared on the **same graph**, and BFS is reported against its actual objective instead of being declared a distance winner.

## Why this version is portfolio-ready

- One common synthetic network for fair comparison
- Original algorithm implementations instead of black-box calls
- Euclidean A\* heuristic validated against edge costs
- Automated tests enforcing agreement among weighted shortest-path methods
- Reproducible CSV and PNG outputs
- No home address, real route, API key, or private location data

## Repository structure

```text
src/route_optimization/
  algorithms.py    # Dijkstra, A*, SPFA, Floyd-Warshall, BFS
  network.py       # deterministic fictional road network
  analysis.py      # benchmark, CSV export, and visualizations
tests/
  test_algorithms.py
outputs/
  algorithm_comparison.csv
  route_comparison.png
  weighted_costs.png
```

## Run locally

```bash
python -m pip install -e ".[dev]"
python -m route_optimization.analysis
pytest
```

Runtime measurements in the CSV are descriptive microbenchmarks for this small graph, not universal rankings. Algorithmic complexity and graph structure matter more than a single local timing.

## Data and privacy

The graph is fictional and generated directly in `network.py`. Node labels and coordinates are synthetic. Earlier exploratory notebooks were used only as inspiration for the learning objective and are intentionally excluded because they mixed graph definitions and comparison criteria.

## Author

Aaron Fernandez Pinto — Data Science student at Universidad Autónoma de Baja California (UABC).

