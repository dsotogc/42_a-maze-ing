"""Generate perfect mazes using an iterative depth-first search."""

from random import Random

from mazegen.grid import (
    EAST,
    NORTH,
    SOUTH,
    WEST,
    create_grid,
    in_bounds,
    open_passage,
)

from .pattern import place_pattern
from .solver import find_shortest_path


class MazeGenerator:
    """Build a maze with the given dimensions, endpoints and seed.

    Read the walls in grid[y][x] and the closed 42 cells in pattern_cells.
    """

    def __init__(
        self,
        width: int,
        height: int,
        seed: int | None = None,
        *,
        entry: tuple[int, int] = (0, 0),
        exit: tuple[int, int] | None = None
    ) -> None:
        """Create a closed grid with the given dimensions and seed.

        Entry defaults to the top-left, and exit to the bottom-right.
        Raise ValueError for non-positive dimensions or if the endpoints
        are outside the grid or equal. Passages are opened by generate().
        """
        self.width: int = width
        self.height: int = height
        self.seed: int | None = seed
        self.grid: list[list[int]] = create_grid(width, height)
        if exit is None:
            exit = (width - 1, height - 1)
        self.entry: tuple[int, int] = entry
        self.exit: tuple[int, int] = exit
        self.pattern_cells: set[tuple[int, int]] = set()
        self._validate_endpoints(self.grid)

    def generate(self) -> None:
        """Generate a perfect maze from the entry, leaving the 42 closed.

        The same settings and integer seed reproduce the maze. On success,
        grid and pattern_cells are replaced. If the maze is too small
        for the 42, pattern_cells is empty. If the 42 covers an endpoint,
        raise ValueError.
        """
        grid = create_grid(self.width, self.height)
        self._validate_endpoints(grid)
        pattern_cells = place_pattern(self.width, self.height)
        if self.entry in pattern_cells:
            raise ValueError(f"Entry {self.entry} overlaps the 42 pattern.")
        if self.exit in pattern_cells:
            raise ValueError(f"Exit {self.exit} overlaps the 42 pattern.")

        rng = Random(self.seed)
        visited: set[tuple[int, int]] = {self.entry}
        stack: list[tuple[int, int]] = [self.entry]

        while stack:
            x, y = stack[-1]
            neighbours = self._get_unvisited_neighbours(
                x, y, visited, pattern_cells
            )

            if not neighbours:
                stack.pop()
                continue

            nx, ny = rng.choice(neighbours)
            direction: int
            if ny < y:
                direction = NORTH
            elif nx > x:
                direction = EAST
            elif ny > y:
                direction = SOUTH
            else:
                direction = WEST

            open_passage(grid, x, y, direction)
            visited.add((nx, ny))
            stack.append((nx, ny))

        self.grid = grid
        self.pattern_cells = pattern_cells

    def solve(self) -> str:
        """Find a shortest path from entry to exit using the current walls.

        Return its moves as a string of N, E, S and W. Raise ValueError if
        entry or exit is invalid or there is no path between them.
        """
        self._validate_endpoints(self.grid)
        return find_shortest_path(self.grid, self.entry, self.exit)

    def _validate_endpoints(self, grid: list[list[int]]) -> None:
        """Raise ValueError unless entry and exit are distinct grid cells."""
        entry_x, entry_y = self.entry
        if not in_bounds(grid, entry_x, entry_y):
            raise ValueError(f"Entry {self.entry} is outside the maze.")
        exit_x, exit_y = self.exit
        if not in_bounds(grid, exit_x, exit_y):
            raise ValueError(f"Exit {self.exit} is outside the maze.")
        if self.entry == self.exit:
            raise ValueError("Entry and exit must be different.")

    def _get_unvisited_neighbours(
        self,
        x: int,
        y: int,
        visited: set[tuple[int, int]],
        pattern_cells: set[tuple[int, int]]
    ) -> list[tuple[int, int]]:
        """Find neighbours of (x, y) that the DFS can still visit.

        Check north, east, south and west. Skip visited cells and the 42.
        """
        neighbours: list[tuple[int, int]] = []

        for cell in ((x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y)):
            nx, ny = cell
            if not (0 <= nx < self.width and 0 <= ny < self.height):
                continue
            if cell not in visited and cell not in pattern_cells:
                neighbours.append(cell)

        return neighbours
