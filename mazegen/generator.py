"""Generate perfect mazes using an iterative depth-first search."""

from random import Random

from mazegen.grid import EAST, NORTH, SOUTH, WEST, create_grid, open_passage


class MazeGenerator:
    """Keep the maze parameters and its grid of walls.

    width and height are the number of columns and rows.
    Pass an integer seed to repeat the same maze.
    """

    def __init__(
        self,
        width: int,
        height: int,
        seed: int | None = None
    ) -> None:
        """Create a closed grid with the given dimensions and seed.

        Raise ValueError if width or height is zero or negative.
        No passages are opened until generate() is called.
        """
        self.width: int = width
        self.height: int = height
        self.seed: int | None = seed
        self.grid: list[list[int]] = create_grid(width, height)

    def generate(self) -> None:
        """Generate a perfect maze from (0, 0), replacing the current grid.

        Start with fresh walls, visited cells and random state each time.
        The same integer seed repeats the maze; None leaves it unfixed.
        Store the result in self.grid and return nothing.
        """
        self.grid = create_grid(self.width, self.height)
        rng = Random(self.seed)
        visited: set[tuple[int, int]] = {(0, 0)}
        stack: list[tuple[int, int]] = [(0, 0)]

        while stack:
            x, y = stack[-1]
            neighbours = self._get_unvisited_neighbours(x, y, visited)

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

            open_passage(self.grid, x, y, direction)
            visited.add((nx, ny))
            stack.append((nx, ny))

    def _get_unvisited_neighbours(
        self,
        x: int,
        y: int,
        visited: set[tuple[int, int]]
    ) -> list[tuple[int, int]]:
        """Return unvisited neighbours of (x, y) inside the grid.

        visited contains the coordinates already reached by DFS.
        Check north, east, south and west in that order.
        """
        neighbours: list[tuple[int, int]] = []

        if y > 0 and (x, y - 1) not in visited:
            neighbours.append((x, y - 1))
        if x + 1 < self.width and (x + 1, y) not in visited:
            neighbours.append((x + 1, y))
        if y + 1 < self.height and (x, y + 1) not in visited:
            neighbours.append((x, y + 1))
        if x > 0 and (x - 1, y) not in visited:
            neighbours.append((x - 1, y))

        return neighbours
