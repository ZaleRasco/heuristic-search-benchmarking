# Heuristic search benchmarking

How much work does a heuristic save? On 100 paired traveling salesman trials, A* expanded **43.7% fewer states** than uniform-cost search. In a separate grid navigation experiment, A* generated fewer nodes but took longer to run.

This repository preserves Zale Rasco’s University of Maine COS 470 project. Exploration began in September 2022. The code, data and R Markdown analysis come from the April 2023 submission. The verification script and this README were added in December 2026.

## Reproduce the results

From the repository root, run the following command with Python 3.10 or later. No third-party Python packages are required.

```sh
python3 verify.py
```

[verify.py](verify.py) calculates the means from all five [CSV files](Data/) and checks both solvers on the [logged graphs](Runs/Traveling_Salesman.txt). The logs and the CSVs are separate samples.

| Experiment | Pairs | Uniform-cost | A* | Change in mean |
|---|---:|---:|---:|---:|
| [Traveling salesman states expanded](Data/SALESMAN_uni_vs_astar_nodes.csv) | 100 | 402.14 | 226.30 | −43.7% |
| [Grid neighbors generated](Data/uni_vs_astar_nodes.csv) | 100 | 303.21 | 92.79 | −69.4% |
| [Grid runtime](Data/uni_vs_astar_runtimes.csv) | 101 | 3.07 ms | 11.84 ms | 3.86× as long |

### Traveling salesman

[The two solvers](Source/py_salesman.py) search partial tours on complete graphs with symmetric, randomly generated edge weights. Maine city names label the vertices. The distances are synthetic. A* adds the cheapest edge from the current city to any unvisited city as a lower bound, falling back to zero when none remain.

For each of 54 saved seven-city graphs, the verifier fixes the starting city and enumerates all 720 orders of the remaining cities. It checks that each tour visits every city once, returns to its start and has the minimum cost. All 108 logged tours and both solvers on replay passed. These checks cover the logged graphs only. Tie-breaking can change the route and expansion count.

### Robot navigation

[The simulator](Source/py_simulator.py) includes reflex, model-based, hill-climbing, uniform-cost and A* agents. The graph search agents reconstruct a path from parent pointers and translate it into robot movements. The simulator counts neighbors at generation time, even though the original counter and [R analysis](Statistical_Analysis.Rmd) call them expansions.

The grid implementation scans a list to select the next node and repeatedly evaluates the heuristic. Profiling would help isolate the cost of those operations. The implementation marks cells when generated and does not reopen them, so the TSP optimality check does not establish shortest paths on the grid.

To run the original five-agent demo from the repository root, use the following command. It writes dated logs to `Runs/` and replaces demo logs from the same day.

```sh
python3 Source/run-assignment.py
```

The original random seeds and a complete CSV generation driver are unavailable. The saved observations support reanalysis of the paired comparisons. Fresh runs will differ.

## Attribution

Zale Rasco implemented the robot agents, adapted the course-provided simulator skeleton, wrote the standalone traveling salesman solvers and analyzed the comparisons in R. The original source headers and support modules are preserved. The later verifier is separate from the coursework.
