"""Store maze walls in a grid, using four bits per cell."""

NORTH: int = 0b0001
EAST: int = 0b0010
SOUTH: int = 0b0100
WEST: int = 0b1000
ALL_WALLS: int = NORTH | EAST | SOUTH | WEST


def create_grid(width: int, height: int) -> list[list[int]]:
    """Create a grid with width columns and height rows.

    Each cell starts with all four walls closed.
    The returned grid is accessed as grid[y][x].
    Raise ValueError if width or height is zero or negative.
    """
    if width <= 0 or height <= 0:
        raise ValueError("Maze width and height must be positive.")

    grid: list[list[int]] = []
    for _ in range(height):
        row: list[int] = []
        for _ in range(width):
            row.append(ALL_WALLS)
        grid.append(row)
    return grid


def in_bounds(grid: list[list[int]], x: int, y: int) -> bool:
    """Return True if (x, y) is inside grid.

    x is the column and y is the row.
    Empty grids and negative coordinates return False.
    """
    if y < 0 or y >= len(grid):
        return False
    if x < 0 or x >= len(grid[y]):
        return False
    return True


def has_wall(
    grid: list[list[int]],
    x: int,
    y: int,
    direction: int
) -> bool:
    """Check the wall at grid[y][x] in the given direction.

    Return True if it is closed, False if it is open.
    direction must be NORTH, EAST, SOUTH or WEST.
    Raise IndexError for an invalid cell, or ValueError for a bad direction.
    """
    _validate_cell_and_direction(grid, x, y, direction)
    return bool(grid[y][x] & direction)


def open_passage(
    grid: list[list[int]],
    x: int,
    y: int,
    direction: int
) -> None:
    """Open a passage from (x, y) in the given direction.

    Update grid in place, opening the neighbour's opposite wall too.
    direction must be NORTH, EAST, SOUTH or WEST.
    Raise IndexError for an invalid starting cell, or ValueError if the
    direction is invalid or leads outside the grid. Return nothing.
    """
    nx, ny, opposite = _get_neighbour(grid, x, y, direction)
    grid[y][x] &= ~direction
    grid[ny][nx] &= ~opposite


def close_passage(
    grid: list[list[int]],
    x: int,
    y: int,
    direction: int
) -> None:
    """Close a passage from (x, y) in the given direction.

    Update grid in place, closing the neighbour's opposite wall too.
    direction must be NORTH, EAST, SOUTH or WEST.
    Raise IndexError for an invalid starting cell, or ValueError if the
    direction is invalid or leads outside the grid. Return nothing.
    """
    nx, ny, opposite = _get_neighbour(grid, x, y, direction)
    grid[y][x] |= direction
    grid[ny][nx] |= opposite


def _validate_cell_and_direction(
    grid: list[list[int]],
    x: int,
    y: int,
    direction: int
) -> None:
    """Check that (x, y) is inside grid and direction is a cardinal wall.

    Raise IndexError for an invalid cell, or ValueError for a bad direction.
    Return nothing if both are valid.
    """
    if not in_bounds(grid, x, y):
        raise IndexError(f"Cell ({x}, {y}) is outside the maze.")
    if direction not in (NORTH, EAST, SOUTH, WEST):
        raise ValueError("Direction must be NORTH, EAST, SOUTH or WEST.")


def _get_neighbour(
    grid: list[list[int]],
    x: int,
    y: int,
    direction: int
) -> tuple[int, int, int]:
    """Find the neighbour of (x, y) in the given direction within grid.

    Return its x and y coordinates, followed by its opposite wall mask.
    Raise IndexError for an invalid starting cell, or ValueError if the
    direction is invalid or leads outside the grid.
    """
    _validate_cell_and_direction(grid, x, y, direction)

    nx: int = x
    ny: int = y
    opposite: int

    if direction == NORTH:
        ny = y - 1
        opposite = SOUTH
    elif direction == EAST:
        nx = x + 1
        opposite = WEST
    elif direction == SOUTH:
        ny = y + 1
        opposite = NORTH
    else:
        nx = x - 1
        opposite = EAST

    if not in_bounds(grid, nx, ny):
        raise ValueError("Cannot open or close a passage outside the maze.")
    return nx, ny, opposite
