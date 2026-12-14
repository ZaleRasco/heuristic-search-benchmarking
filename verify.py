"""Recompute the paired summaries and check archived and replayed TSP tours."""
import ast
import csv
from itertools import permutations
from pathlib import Path
import re
from statistics import mean

from Source.py_salesman import Node, astar_search, uniform_search

ROOT = Path(__file__).resolve().parent


def summarize(filename):
    with (ROOT / "Data" / filename).open(newline="") as stream:
        rows = csv.reader(stream, skipinitialspace=True)
        first, second = next(rows)
        pairs = [(float(a), float(b)) for a, b in rows]
    x, y = map(mean, zip(*pairs))
    print(f"{filename} ({len(pairs)} pairs): {first} {x:.6g}, {second} {y:.6g}, "
          f"change {100 * (y / x - 1):+.2f}%")


def check_graph(block):
    roads = {city: ast.literal_eval(edges) for city, edges in
             re.findall(r"^(.+?) -> (\{.*\})", block, re.MULTILINE)}
    routes = re.findall(r"total distance (\d+):\n([^\n]+)", block)
    if len(roads) != 7 or len(routes) != 2:
        raise ValueError("Expected a seven-city graph and two solver outputs")
    cities = list(roads)
    start = cities[0]

    def distance(tour):
        return sum(roads[a][b] for a, b in zip(tour, tour[1:]))

    optimum = min(distance((start, *order, start))
                  for order in permutations(cities[1:]))

    def check(tour, cost):
        if (len(tour) != 8 or tour[0] != tour[-1] or set(tour) != set(cities)
                or distance(tour) != cost or cost != optimum):
            raise ValueError(f"Invalid tour or cost on graph starting at {start}")

    for cost, route in routes:
        check(route.strip().split(" -> "), int(cost))
    for solver in (uniform_search, astar_search):
        result, _ = solver(Node(tour=[start]), cities, roads)
        check(result.tour, result.cost)


if __name__ == "__main__":
    for filename in ("SALESMAN_uni_vs_astar_nodes.csv", "uni_vs_astar_nodes.csv",
                     "uni_vs_astar_runtimes.csv", "taxi_vs_euclid_nodes.csv",
                     "taxi_vs_euclid_runtimes.csv"):
        summarize(filename)
    log = (ROOT / "Runs/Traveling_Salesman.txt").read_text(encoding="utf-8")
    graphs = log.split("List of road connections:")[1:]
    if len(graphs) != 54:
        raise ValueError(f"Expected 54 logged graphs, got {len(graphs)}")
    for graph in graphs:
        check_graph(graph)
    print("All 108 archived tours and 108 new solver results matched the exhaustive optima.")
