"""Place the closed cells that draw the 42 pattern."""

_PATTERN: tuple[str, ...] = (
    "#...###",
    "#.....#",
    "#.....#",
    "###.###",
    "..#.#..",
    "..#.#..",
    "..#.###",
)
_PATTERN_WIDTH: int = len(_PATTERN[0])
_PATTERN_HEIGHT: int = len(_PATTERN)


def place_pattern(
    width: int,
    height: int,
    reserved_cells: set[tuple[int, int]] | None = None
) -> set[tuple[int, int]]:
    """Place the 42 as close to the centre as possible.

    Keep reserved cells free. Return an empty set if no position works.
    """
    max_left = width - _PATTERN_WIDTH
    max_top = height - _PATTERN_HEIGHT
    if max_left < 0 or max_top < 0:
        return set()
    if reserved_cells is None:
        reserved_cells = set()

    centre_left = width // 2 - _PATTERN_WIDTH // 2
    centre_top = height // 2 - _PATTERN_HEIGHT // 2
    pattern = _pattern_at(centre_left, centre_top)
    if not pattern.intersection(reserved_cells):
        if _leaves_connected_area(
            width, height, centre_left, centre_top, pattern
        ):
            return pattern

    best_pattern: set[tuple[int, int]] = set()
    best_distance: int | None = None
    for top in range(max_top + 1):
        for left in range(max_left + 1):
            distance = abs(left - centre_left) + abs(top - centre_top)
            if best_distance is not None and distance >= best_distance:
                continue
            pattern = _pattern_at(left, top)
            if pattern.intersection(reserved_cells):
                continue
            if _leaves_connected_area(width, height, left, top, pattern):
                best_pattern = pattern
                best_distance = distance
    return best_pattern


def _pattern_at(left: int, top: int) -> set[tuple[int, int]]:
    """Return the closed cells when the pattern starts at (left, top)."""
    cells: set[tuple[int, int]] = set()
    for y, row in enumerate(_PATTERN, start=top):
        for x, mark in enumerate(row, start=left):
            if mark == "#":
                cells.add((x, y))
    return cells


def _leaves_connected_area(
    width: int,
    height: int,
    left: int,
    top: int,
    pattern: set[tuple[int, int]]
) -> bool:
    """Check that the 42 doesn't split the maze.

    One cell of margin is enough because there are no obstacles beyond it.
    """
    first_x = max(0, left - 1)
    first_y = max(0, top - 1)
    stop_x = min(width, left + _PATTERN_WIDTH + 1)
    stop_y = min(height, top + _PATTERN_HEIGHT + 1)

    remaining: set[tuple[int, int]] = set()
    for y in range(first_y, stop_y):
        for x in range(first_x, stop_x):
            if (x, y) not in pattern:
                remaining.add((x, y))

    start = remaining.pop()
    stack = [start]
    while stack:
        x, y = stack.pop()
        for cell in ((x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y)):
            if cell in remaining:
                remaining.remove(cell)
                stack.append(cell)
    return not remaining
