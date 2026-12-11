"""Generate, save and display a maze from a configuration file."""

import sys
from os.path import exists, samefile

from application.config import MazeConfig, read_config
from application.output import write_maze
from application.terminal import run_terminal
from mazegen import MazeGenerator


def _generate_and_save(
    config: MazeConfig,
    config_path: str,
    seed: int | None = None,
) -> tuple[MazeGenerator, str]:
    """Return a new maze and its solution after saving them to disk."""
    output_path = config.output_file
    if exists(output_path) and samefile(config_path, output_path):
        raise ValueError("OUTPUT_FILE must not overwrite the config file.")

    maze = MazeGenerator(
        width=config.width,
        height=config.height,
        seed=seed,
        entry=config.entry,
        exit=config.exit,
        perfect=config.perfect,
    )
    maze.generate()
    solution = maze.solve()
    write_maze(output_path, maze.grid, maze.entry, maze.exit, solution)
    return maze, solution


def main() -> int:
    """Run the command and return its exit status."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return 2

    config_path = sys.argv[1]
    try:
        config = read_config(config_path)
        maze, solution = _generate_and_save(config, config_path, config.seed)

        def regenerate() -> tuple[MazeGenerator, str]:
            """Generate and save another maze without a fixed seed."""
            return _generate_and_save(config, config_path)

        run_terminal(maze, solution, regenerate)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130

    return 0


if __name__ == "__main__":
    sys.exit(main())
