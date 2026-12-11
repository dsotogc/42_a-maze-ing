"""Render mazes in the terminal and handle interactive controls."""

from collections.abc import Callable

from mazegen import MazeGenerator
from mazegen.grid import EAST, NORTH, SOUTH, WEST, has_wall

_RESET: str = "\033[0m"
_CLEAR_SCREEN: str = "\033[2J\033[H"
_EMPTY_TILE: str = "  "
_ENTRY_TILE: str = f"\033[1;30;102mEN{_RESET}"
_EXIT_TILE: str = f"\033[1;97;101mEX{_RESET}"
_PATH_TILE: str = f"\033[106m  {_RESET}"

_WALL_COLORS: tuple[tuple[str, str], ...] = (
    ("White", "\033[47m"),
    ("Blue", "\033[44m"),
    ("Green", "\033[42m"),
    ("Yellow", "\033[43m"),
    ("Magenta", "\033[45m"),
    ("Red", "\033[41m"),
)

_PATTERN_COLORS: tuple[tuple[str, str], ...] = (
    ("Gray", "\033[100m"),
    ("Bright Yellow", "\033[103m"),
    ("Bright Blue", "\033[104m"),
    ("Bright Magenta", "\033[105m"),
    ("Bright Green", "\033[102m"),
    ("Bright White", "\033[107m"),
)

_MOVES: dict[str, tuple[int, int]] = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0),
}


def render_maze(
    grid: list[list[int]],
    entry: tuple[int, int],
    exit_cell: tuple[int, int],
    pattern_cells: set[tuple[int, int]],
    solution: str = "",
    *,
    show_path: bool = False,
    wall_color: str = _WALL_COLORS[0][1],
    pattern_color: str = _PATTERN_COLORS[0][1],
) -> str:
    """Build an ANSI-colored terminal representation of the maze.

    Show walls, entry, exit, the 42 pattern, and optionally the shortest path.
    Raise ValueError if grid is empty or solution contains invalid moves.
    """
    if not grid or not grid[0]:
        raise ValueError("Maze grid cannot be empty.")

    height = len(grid)
    width = len(grid[0])
    wall_tile = f"{wall_color}  {_RESET}"
    pattern_tile = f"{pattern_color}  {_RESET}"
    path_tiles: set[tuple[int, int]] = set()
    if show_path and solution:
        path_tiles = _trace_path_tiles(entry, solution)

    rows: list[str] = []
    for cy in range(2 * height + 1):
        row_tiles: list[str] = []
        for cx in range(2 * width + 1):
            row_tiles.append(
                _select_tile(
                    grid,
                    cx,
                    cy,
                    entry,
                    exit_cell,
                    pattern_cells,
                    path_tiles,
                    wall_tile,
                    pattern_tile,
                )
            )
        rows.append("".join(row_tiles))
    return "\n".join(rows)


def run_terminal(
    maze: MazeGenerator,
    solution: str,
    regenerate: Callable[[], tuple[MazeGenerator, str]],
) -> None:
    """Display the maze and process interactive terminal commands."""
    show_path = False
    wall_index = 0
    pattern_index = 0
    message = ""

    while True:
        wall_name, wall_color = _WALL_COLORS[wall_index]
        pattern_name, pattern_color = _PATTERN_COLORS[pattern_index]

        print(_CLEAR_SCREEN, end="")
        print(
            render_maze(
                maze.grid,
                maze.entry,
                maze.exit,
                maze.pattern_cells,
                solution,
                show_path=show_path,
                wall_color=wall_color,
                pattern_color=pattern_color,
            )
        )
        print()
        if not maze.pattern_cells:
            print("Error: maze is too small to display the 42 pattern.")
        if message:
            print(message)
            message = ""

        _print_menu(wall_name, pattern_name, show_path)
        try:
            choice = input("Choice? (1-5): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if choice == "1":
            try:
                maze, solution = regenerate()
            except (ValueError, OSError) as exc:
                message = f"Error regenerating maze: {exc}"
        elif choice == "2":
            show_path = not show_path
        elif choice == "3":
            wall_index = (wall_index + 1) % len(_WALL_COLORS)
        elif choice == "4":
            pattern_index = (pattern_index + 1) % len(_PATTERN_COLORS)
        elif choice in ("5", "q", "quit"):
            break
        else:
            message = "Invalid choice. Please enter a number from 1 to 5."


def _print_menu(wall_name: str, pattern_name: str, show_path: bool) -> None:
    """Print the interactive controls and current display state."""
    path_state = "ON" if show_path else "OFF"
    print("=== A-Maze-ing ===")
    print(f"Wall: {wall_name} | 42: {pattern_name} | Path: {path_state}")
    print("1. Re-generate a new maze")
    print("2. Show / Hide the shortest path")
    print("3. Rotate the wall colours")
    print("4. Rotate the 42 colours")
    print("5. Quit")


def _select_tile(
    grid: list[list[int]],
    cx: int,
    cy: int,
    entry: tuple[int, int],
    exit_cell: tuple[int, int],
    pattern_cells: set[tuple[int, int]],
    path_tiles: set[tuple[int, int]],
    wall_tile: str,
    pattern_tile: str,
) -> str:
    """Return the rendered 2-column tile at canvas coordinates (cx, cy)."""
    if cx % 2 == 0 and cy % 2 == 0:
        if _corner_is_wall(grid, cx // 2, cy // 2):
            return wall_tile
        return _EMPTY_TILE

    if cx % 2 == 1 and cy % 2 == 0:
        if _horizontal_wall_closed(grid, cx // 2, cy // 2):
            return wall_tile
        return _PATH_TILE if (cx, cy) in path_tiles else _EMPTY_TILE

    if cx % 2 == 0 and cy % 2 == 1:
        if _vertical_wall_closed(grid, cx // 2, cy // 2):
            return wall_tile
        return _PATH_TILE if (cx, cy) in path_tiles else _EMPTY_TILE

    cell = (cx // 2, cy // 2)
    if cell == entry:
        return _ENTRY_TILE
    if cell == exit_cell:
        return _EXIT_TILE
    if cell in pattern_cells:
        return pattern_tile
    if (cx, cy) in path_tiles:
        return _PATH_TILE
    return _EMPTY_TILE


def _corner_is_wall(grid: list[list[int]], x: int, y: int) -> bool:
    """Return True if the grid corner at (x, y) touches a closed wall."""
    height = len(grid)
    width = len(grid[0])
    if x == 0 or x == width or y == 0 or y == height:
        return True
    return any((
        has_wall(grid, x - 1, y - 1, EAST),
        has_wall(grid, x - 1, y - 1, SOUTH),
        has_wall(grid, x, y - 1, SOUTH),
        has_wall(grid, x - 1, y, EAST),
    ))


def _horizontal_wall_closed(grid: list[list[int]], x: int, y: int) -> bool:
    """Check whether the horizontal edge above cell (x, y) is closed."""
    if y == 0:
        return has_wall(grid, x, 0, NORTH)
    return has_wall(grid, x, y - 1, SOUTH)


def _vertical_wall_closed(grid: list[list[int]], x: int, y: int) -> bool:
    """Check whether the vertical edge left of cell (x, y) is closed."""
    if x == 0:
        return has_wall(grid, 0, y, WEST)
    return has_wall(grid, x - 1, y, EAST)


def _trace_path_tiles(
    entry: tuple[int, int],
    solution: str,
) -> set[tuple[int, int]]:
    """Convert a NESW solution string into canvas tile coordinates."""
    tiles: set[tuple[int, int]] = set()
    x, y = entry
    for move in solution:
        if move not in _MOVES:
            raise ValueError(f"Invalid move '{move}' in solution path.")
        dx, dy = _MOVES[move]
        nx, ny = x + dx, y + dy
        tiles.add((x + nx + 1, y + ny + 1))
        tiles.add((2 * nx + 1, 2 * ny + 1))
        x, y = nx, ny
    return tiles
