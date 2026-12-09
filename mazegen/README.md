# mazegen

`mazegen` generates and solves mazes in Python 3.10 or later. It has no
runtime dependencies.

```python
from mazegen import MazeGenerator

maze = MazeGenerator(
    width=20, height=15, seed=42, entry=(0, 0), exit=(19, 14)
)
maze.generate()

walls = maze.grid[0][0]
path = maze.solve()
```

Coordinates are `(x, y)`, starting at the top-left. Entry and exit default to
the top-left and bottom-right cells. With the same settings and integer seed,
`generate()` produces the same maze.

By default, the generator makes a Pac-Man board with loops. Pass `perfect=True`
for a maze with no loops.

- `maze.grid[y][x]` holds the walls of each cell. The values `1`, `2`, `4` and
  `8` stand for a closed north, east, south and west wall, respectively.
- `maze.pattern_cells` contains the fully closed cells that draw the `42`. It is
  empty if the pattern cannot fit.
- `maze.solve()` reads the current grid and returns the shortest route as a
  string of `N`, `E`, `S` and `W` moves. It raises `ValueError` if there is no
  path.
