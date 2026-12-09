"""Generate perfect mazes and Pac-Man boards."""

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

from .pacman import MIN_LOOPS, add_pacman_passages
from .pattern import place_pattern
from .solver import find_shortest_path

_PACMAN_ATTEMPTS = 8
_MAX_DEAD_ENDS = 2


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
        exit: tuple[int, int] | None = None,
        perfect: bool = False
    ) -> None:
        """Create a closed grid with the given dimensions and seed.

        Entry defaults to the top-left, and exit to the bottom-right.
        Set perfect=True to build a maze without loops.
        Raise ValueError for non-positive dimensions or if the endpoints
        are outside the grid or equal. Passages are opened by generate().
        """
        self.width: int = width
        self.height: int = height
        self.seed: int | None = seed
        self.perfect: bool = perfect
        self.grid: list[list[int]] = create_grid(width, height)
        if exit is None:
            exit = (width - 1, height - 1)
        self.entry: tuple[int, int] = entry
        self.exit: tuple[int, int] = exit
        self.pattern_cells: set[tuple[int, int]] = set()
        self._validate_endpoints(self.grid)

    def generate(self) -> None:
        """Build a fresh maze and leave the 42 closed when it fits.

        The same settings and integer seed reproduce the maze. On success,
        grid and pattern_cells are replaced. An empty pattern_cells means
        the 42 couldn't fit. Raise ValueError if it covers an endpoint or a
        playable Pac-Man board cannot be made.
        """
        grid = create_grid(self.width, self.height)
        self._validate_endpoints(grid)
        reserved_cells: set[tuple[int, int]] = set()
        if not self.perfect:
            possible_loops = (self.width - 1) * (self.height - 1)
            if possible_loops < MIN_LOOPS:
                raise ValueError("Pac-Man mode needs room for two loops.")
            reserved_cells = {
                (0, 0),
                (self.width - 1, 0),
                (0, self.height - 1),
                (self.width - 1, self.height - 1),
                (self.width // 2, self.height // 2),
            }
        pattern_cells = place_pattern(
            self.width, self.height, reserved_cells=reserved_cells
        )
        if self.entry in pattern_cells:
            raise ValueError(f"Entry {self.entry} overlaps the 42 pattern.")
        if self.exit in pattern_cells:
            raise ValueError(f"Exit {self.exit} overlaps the 42 pattern.")

        rng = Random(self.seed)
        if self.perfect:
            self._carve(grid, pattern_cells, rng)
        else:
            grid = self._generate_pacman(grid, pattern_cells, rng)

        self.grid = grid
        self.pattern_cells = pattern_cells

    def _generate_pacman(
        self,
        grid: list[list[int]],
        pattern_cells: set[tuple[int, int]],
        rng: Random
    ) -> list[list[int]]:
        """Try to remove all dead ends, keeping the best playable board."""
        best_grid: list[list[int]] | None = None
        best_dead_ends = _MAX_DEAD_ENDS + 1
        for attempt in range(_PACMAN_ATTEMPTS):
            if attempt > 0:
                grid = create_grid(self.width, self.height)
            self._carve(grid, pattern_cells, rng)
            loops, dead_ends = add_pacman_passages(grid, pattern_cells, rng)
            if loops < MIN_LOOPS:
                continue
            if dead_ends == 0:
                return grid
            if dead_ends < best_dead_ends:
                best_grid = grid
                best_dead_ends = dead_ends

        if best_grid is None:
            raise ValueError("Could not generate a playable Pac-Man board.")
        return best_grid

    def _carve(
        self,
        grid: list[list[int]],
        pattern_cells: set[tuple[int, int]],
        rng: Random
    ) -> None:
        """Carve a perfect maze from the entry using the closed grid."""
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
