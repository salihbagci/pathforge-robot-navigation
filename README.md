# PathForge 2.0 | Grid navigation lab
Interactive path planning in Python and Pygame. Switch between Turkish and English from the header.

![Live fleet simulation](demo.gif)

## Run
From the extracted project folder, run once to create the environment. Skip the first line if the PathForge 1 environment already exists.
~~~sh
conda env create -f environment.yml
conda activate pathforge
python app.py
~~~
Alternatively install requirements.txt with Python 3.12 in a virtual environment.

## Experiments
* Simulation — choose a planner using 1–6. Watch the search replay, then draw a wall across the route to trigger replanning from the current cell.
* Race — select two planners below their grids. Each lane advances one edge per tick after the replay. Finish ticks measure distance plus waits, not CPU time. Both lanes share the same map but do not collide.
* Fleet — three robots on the demo map. Each avoids the other robots and their goals. Priority follows robot number. Only the first robot's planning metrics appear in the chart. Narrow corridors can cause deadlock or oscillation. This is a local policy without global multi-agent optimality or guaranteed arrival.

![Race](mode1.png)

## Controls
Space starts or pauses. Left drag draws, right drag erases. Shift-click moves the start. Ctrl-click moves the goal. R randomizes, C clears, D loads the demo. S overwrites map.json with the primary start, goal and static walls. L restores that layout. M toggles vertical obstacles in free launch cells. Switching planners, modes or endpoints resets playback and removes movers. The slider sets target ticks per second. Replay shows up to 22 search events per tick, then starts movement.

## Evaluation
Run python -m unittest -v and python benchmark.py. The CSV records medians of 21 independent cold runs per method. Live bars show relative planning time on the last update. Incremental D* Lite retains costs and repairs changed edges until reset. Its live times may cover only repairs. RRT counts inserted vertices, other methods count expansions. The discrete RRT variant grows one cell toward samples with 15% goal bias and seed 42. The grid has unit edge costs, four neighbors and no vehicle dynamics. BFS and Dijkstra use a common heap with FIFO tie breaking. A* uses Manhattan distance.

## Architecture
app.py handles events and rendering. simulation.py coordinates movement and reservations. planner.py contains search algorithms and D* Lite state. Tests use fixed seeds and compare repaired routes with BFS. Bundled DejaVu fonts are covered by FONT-LICENSE.txt.

## Multi-map benchmark
Run `python benchmark_maps.py` for 20 deterministic grid layouts (four obstacle densities, five seeds), six planners and five timing repeats per planner/map pair. The generated `benchmark_maps_latest.csv` records reachability, success, path length, BFS baseline length, visited nodes and median timing. It is a cold-search experiment, not a benchmark of incremental D* Lite repairs. No new timing results are claimed until executed.
