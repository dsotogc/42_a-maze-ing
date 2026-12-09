*This project has been created as part of the 42 curriculum by dsoto-ga, rtapiado.*

# A-Maze-ing

## Description

A-Maze-ing generates perfect mazes and Pac-Man boards. The reusable `mazegen`
library builds a maze with an iterative depth-first search, adds alternative
routes in Pac-Man mode, and finds the shortest path with breadth-first search.

## Instructions

### Build the wheel

From the repository root, using Python 3.10 or later:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install build
python -m build --wheel --outdir .
```

This creates `mazegen-0.1.0-py3-none-any.whl` in the repository root. To install
directly from source instead, run `make install` in an active virtual
environment.

### Install and use `mazegen`

In the environment for the project that will use the library, run:

```sh
python -m pip install /path/to/mazegen-0.1.0-py3-none-any.whl
```

Run this example outside the A-Maze-ing checkout to test the installed copy:

```python
from mazegen import MazeGenerator

maze = MazeGenerator(width=20, height=15, seed=42, entry=(0, 0), exit=(19, 14))
maze.generate()
print(maze.grid[0][0])
print(maze.solve())
```

`maze.grid[y][x]` gives the wall mask for a cell. The bits `1`, `2`, `4` and `8`
mark closed north, east, south and west walls. `maze.pattern_cells` gives the
coordinates of the `42`, and `maze.solve()` returns the shortest path as a
string of `N`, `E`, `S` and `W` moves.

Change the dimensions, endpoints or seed in the constructor to generate a
different maze. Pac-Man mode is the default; pass `perfect=True` for a maze
without loops. More details are in [the library guide](mazegen/README.md),
which is also included in the wheel.
