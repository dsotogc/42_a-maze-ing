*This project has been created as part of the 42 curriculum by dsoto-ga, rtapiado.*

# A-Maze-ing

## Description

A-Maze-ing is an interactive terminal application that generates perfect mazes
and Pac-Man boards from a configuration file. It saves the maze and its
shortest solution to a hexadecimal text file and displays the walls, entrance,
exit and `42` pattern in the terminal.

## Instructions

### Run the application

Run from the repository root with Python 3.10 or later. The application has no
runtime dependencies outside the standard library.

```sh
python3 a_maze_ing.py config.txt
```

The script takes one argument: the path to a configuration file. Use
`make run` to start with `config.txt` or `make debug` to open the same command in
`pdb`. Type `c` at the debugger prompt to run the application.

| Key | Action |
| --- | --- |
| `1` | Generate a new maze and save it to the same output file. |
| `2` | Show or hide the shortest path. It starts hidden. |
| `3` | Cycle through the wall colours. |
| `4` | Cycle through the `42` pattern colours. |
| `5` | Quit. |

### Development commands

In an active virtual environment, `make install` installs the reusable
`mazegen` package from source. Install the lint tools with
`python -m pip install flake8 mypy`, then run `make lint` or `make lint-strict`.
`make clean` removes Python caches and intermediate build files.

## Configuration

Use one `KEY=VALUE` pair per line. Blank lines and lines beginning with `#` are
ignored. Setting names are case-insensitive; unknown or duplicate keys are
rejected.

```ini
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=False
# SEED=42
```

| Key | Required | Meaning |
| --- | --- | --- |
| `WIDTH`, `HEIGHT` | Yes | Positive integers giving the number of columns and rows. |
| `ENTRY`, `EXIT` | Yes | Two distinct cells inside the grid, each given as `x,y`. The top-left cell is `0,0`. |
| `OUTPUT_FILE` | Yes | Where to save the maze. A relative path is resolved from the directory in which the command is run. |
| `PERFECT` | Yes | `True` generates a maze without loops; `False` generates a Pac-Man board with alternative routes. The value is case-insensitive. |
| `SEED` | No | An integer that reproduces the first maze with the same settings. If omitted, the first maze is random. The menu's regenerate action uses fresh randomness even if `SEED` was set. |

If the `42` pattern does not fit, the program prints a message and shows the
maze without it. If the chosen pattern overlaps the entry or exit, the program
reports an invalid configuration.

### Output file

The file contains `HEIGHT` rows of `WIDTH` hexadecimal digits, one per cell.
The bits `1`, `2`, `4` and `8` indicate closed north, east, south and west
walls. For example, `A` means the east and west walls are closed.

A blank line follows the grid. The last three lines contain the entry as
`x,y`, the exit as `x,y`, and the shortest path as a sequence of `N`, `E`, `S`
and `W` moves. Every line ends with `\n`. The path is saved even when it is
hidden in the terminal.

## Maze generation and solving

We compared iterative depth-first search (DFS), randomized Prim's algorithm
and randomized Kruskal's algorithm. Prim's keeps a frontier and picks where to
expand from it, usually producing more short branches. Kruskal's considers
walls in random order and opens a wall only when it joins two separate groups
of cells. We chose DFS because a stack and a visited set make the carving and
backtracking easy to follow, and we liked the long corridors it tends to
produce. Using an explicit stack also avoids Python's recursion limit.

DFS starts at the entrance and visits the available cells, leaving the `42`
cells closed. This builds a connected maze without cycles. In Pac-Man mode,
the generator opens extra passages to remove dead ends and create at least
two independent loops, while avoiding open `3×3` areas. It looks for a board
with zero dead ends and can keep a valid board with up to two.

To solve the maze, breadth-first search (BFS) explores the open passages in
order of distance from the entrance. Each move costs one step, so the first
route found to the exit is a shortest one in either mode.

## Reuse the `mazegen` library

`mazegen` contains the maze generator and solver. Configuration parsing,
file export and the interactive terminal are part of the application.
The library is distributed under the [MIT licence](LICENSE.md).

### Build the wheel

From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install build
python -m build --wheel --outdir .
```

This creates `mazegen-0.1.0-py3-none-any.whl` in the repository root.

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

To test the full application with the installed wheel, copy `a_maze_ing.py`,
`config.txt` and `application/` into a separate directory without the local
`mazegen/` source tree, then run `python3 a_maze_ing.py config.txt` there.

## Team and project management

- **dsoto-ga** worked on the reusable generator and solver, packaged
  `mazegen`, and handled configuration parsing and the main application
  entry point.
- **rtapiado** wrote the hexadecimal output writer and the interactive
  terminal, including maze rendering and menu controls.

We started with the wall representation, generation and solving, then
packaged `mazegen` and split the application work. The Pac-Man constraints led
us to revise the shape of the `42` so the pattern itself would force fewer
dead ends. Keeping the library separate let us test generation independently
and build the terminal and export around the same grid and solution.

Defining the hand-off between generation, export and display earlier would
have made the final integration easier. We used Git for collaboration, Make
and `pdb` for running and debugging, Flake8 and mypy for code checks, and
`venv`, pip, `build` and setuptools for packaging and installation.

## Resources

- [Maze generation algorithms](https://en.wikipedia.org/wiki/Maze_generation_algorithm):
  recursive backtracking and the randomized Prim's and Kruskal's alternatives.
- [Breadth-first search](https://en.wikipedia.org/wiki/Breadth-first_search):
  finding shortest paths in an unweighted graph.
- [Python `random` documentation](https://docs.python.org/3/library/random.html):
  dedicated random generators and reproducible seeds.
- [Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/):
  building and installing the reusable package.

We used AI as a tool to consult information, validate code and propose
improvements. It helped compare generation approaches, review Python code and
edge cases, check the package and application integration, and draft this
README.
