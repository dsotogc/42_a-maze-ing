"""Write generated mazes to the hexadecimal output file."""

_VALID_MOVES: frozenset[str] = frozenset("NESW")


def write_maze(
    path: str,
    grid: list[list[int]],
    entry: tuple[int, int],
    exit_cell: tuple[int, int],
    solution: str
) -> None:
    """Write the maze grid, endpoints and shortest path to path.

    Raise ValueError for invalid maze data or OSError if writing fails.
    """
    content = format_maze(grid, entry, exit_cell, solution)
    with open(path, "w", encoding="utf-8", newline="\n") as output_file:
        output_file.write(content)


def format_maze(
    grid: list[list[int]],
    entry: tuple[int, int],
    exit_cell: tuple[int, int],
    solution: str
) -> str:
    """Format the maze grid, endpoints and shortest path as file text.

    Each row becomes a line of hexadecimal digits, followed by an empty
    line, the entry coordinates, the exit coordinates and the path moves.
    """
    if not grid or not grid[0]:
        raise ValueError("Maze grid cannot be empty.")

    _validate_solution(solution)

    lines: list[str] = [_format_row(row) for row in grid]
    lines.append("")
    lines.append(f"{entry[0]},{entry[1]}")
    lines.append(f"{exit_cell[0]},{exit_cell[1]}")
    lines.append(solution)
    return "\n".join(lines) + "\n"


def _format_row(row: list[int]) -> str:
    """Convert one row of 4-bit wall masks into hexadecimal digits."""
    digits: list[str] = []
    for cell in row:
        if not 0 <= cell <= 0xF:
            raise ValueError(f"Invalid wall mask: {cell}.")
        digits.append(f"{cell:X}")
    return "".join(digits)


def _validate_solution(solution: str) -> None:
    """Ensure the solution only contains cardinal move letters."""
    for move in solution:
        if move not in _VALID_MOVES:
            raise ValueError(f"Invalid move '{move}' in solution path.")
