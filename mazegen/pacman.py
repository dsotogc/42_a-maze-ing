"""Add alternative routes to a perfect maze."""

from random import Random

from .grid import EAST, SOUTH, close_passage, has_wall, open_passage

MIN_LOOPS = 2


def add_pacman_passages(
    grid: list[list[int]],
    pattern_cells: set[tuple[int, int]],
    rng: Random
) -> tuple[int, int]:
    """Open walls and return how many passages were added and dead ends remain.

    Start with walls that remove two dead ends, then try walls that remove
    one. Add more only if the maze still needs a second loop.
    """
    walls = _closed_passages(grid, pattern_cells)
    rng.shuffle(walls)

    opened = 0
    for minimum_fixed in (2, 1, 0):
        for x, y, nx, ny, direction in walls:
            if minimum_fixed == 0 and opened >= MIN_LOOPS:
                break
            if not has_wall(grid, x, y, direction):
                continue

            dead_ends_fixed = 0
            if _is_dead_end(grid[y][x]):
                dead_ends_fixed += 1
            if _is_dead_end(grid[ny][nx]):
                dead_ends_fixed += 1
            if dead_ends_fixed < minimum_fixed:
                continue

            open_passage(grid, x, y, direction)
            if _opens_square(grid, x, y, nx, ny):
                close_passage(grid, x, y, direction)
            else:
                opened += 1

    dead_ends = 0
    for row in grid:
        for cell in row:
            if _is_dead_end(cell):
                dead_ends += 1
    return opened, dead_ends


def _is_dead_end(cell: int) -> bool:
    """A cell with three closed walls has only one way out."""
    return cell.bit_count() == 3


def _closed_passages(
    grid: list[list[int]],
    pattern_cells: set[tuple[int, int]]
) -> list[tuple[int, int, int, int, int]]:
    """List each closed wall between playable cells once, facing east or south.

    Each item contains the two cells' coordinates and the wall direction.
    """
    width = len(grid[0])
    height = len(grid)
    walls: list[tuple[int, int, int, int, int]] = []
    for y in range(height):
        for x in range(width):
            if (x, y) in pattern_cells:
                continue
            if x + 1 < width and (x + 1, y) not in pattern_cells:
                if has_wall(grid, x, y, EAST):
                    walls.append((x, y, x + 1, y, EAST))
            if y + 1 < height and (x, y + 1) not in pattern_cells:
                if has_wall(grid, x, y, SOUTH):
                    walls.append((x, y, x, y + 1, SOUTH))
    return walls


def _opens_square(
    grid: list[list[int]],
    x: int,
    y: int,
    nx: int,
    ny: int
) -> bool:
    """Look for an open 3x3 square containing both ends of the passage."""
    first_left = max(0, nx - 2)
    last_left = min(x, len(grid[0]) - 3)
    first_top = max(0, ny - 2)
    last_top = min(y, len(grid) - 3)

    for top in range(first_top, last_top + 1):
        for left in range(first_left, last_left + 1):
            if _square_is_open(grid, left, top):
                return True
    return False


def _square_is_open(grid: list[list[int]], left: int, top: int) -> bool:
    """Check only the walls inside the 3x3 square at (left, top)."""
    right = left + 2
    bottom = top + 2
    for y in range(top, bottom + 1):
        for x in range(left, right + 1):
            if x < right and has_wall(grid, x, y, EAST):
                return False
            if y < bottom and has_wall(grid, x, y, SOUTH):
                return False
    return True
