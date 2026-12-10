"""Generate a maze from a configuration file and save it."""

import sys
from os.path import exists, samefile

from application.config import read_config
from application.output import write_maze
from mazegen import MazeGenerator


def main() -> int:
    """Run the command and return its exit status."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return 2

    config_path = sys.argv[1]
    try:
        config = read_config(config_path)
        if exists(config.output_file) and samefile(
            config_path, config.output_file
        ):
            raise ValueError("OUTPUT_FILE must not overwrite the config file.")

        maze = MazeGenerator(
            width=config.width,
            height=config.height,
            seed=config.seed,
            entry=config.entry,
            exit=config.exit,
            perfect=config.perfect,
        )
        maze.generate()
        solution = maze.solve()
        write_maze(
            config.output_file, maze.grid, maze.entry, maze.exit, solution
        )
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if not maze.pattern_cells:
        print(
            "Warning: the 42 pattern does not fit in this maze.",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
