"""Find shortest paths through the maze walls."""

from .grid import EAST, NORTH, SOUTH, WEST, has_wall, in_bounds


def find_shortest_path(
    grid: list[list[int]],
    entry: tuple[int, int],
    exit: tuple[int, int]
) -> str:
    """Find a shortest route between two grid cells as a string of NESW moves.

    Raise ValueError if there is no route.
    """
    queue: list[tuple[int, int]] = [entry]
    next_index = 0
    previous: dict[tuple[int, int], tuple[tuple[int, int], str] | None] = {
        entry: None
    }

    while next_index < len(queue) and exit not in previous:
        cell = queue[next_index]
        next_index += 1
        x, y = cell

        for neighbour, direction in _open_neighbours(grid, x, y):
            if neighbour not in previous:
                previous[neighbour] = (cell, direction)
                queue.append(neighbour)

    if exit not in previous:
        raise ValueError(f"No path from entry {entry} to exit {exit}.")

    path: list[str] = []
    step = previous[exit]
    while step is not None:
        cell, direction = step
        path.append(direction)
        step = previous[cell]
    path.reverse()
    return "".join(path)


def _open_neighbours(
    grid: list[list[int]],
    x: int,
    y: int
) -> list[tuple[tuple[int, int], str]]:
    """Return the reachable neighbours of (x, y) and their move letters."""
    neighbours: list[tuple[tuple[int, int], str]] = []
    if in_bounds(grid, x, y - 1) and not has_wall(grid, x, y, NORTH):
        neighbours.append(((x, y - 1), "N"))
    if in_bounds(grid, x + 1, y) and not has_wall(grid, x, y, EAST):
        neighbours.append(((x + 1, y), "E"))
    if in_bounds(grid, x, y + 1) and not has_wall(grid, x, y, SOUTH):
        neighbours.append(((x, y + 1), "S"))
    if in_bounds(grid, x - 1, y) and not has_wall(grid, x, y, WEST):
        neighbours.append(((x - 1, y), "W"))
    return neighbours
