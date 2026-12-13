"""Read the settings for the maze application."""

_REQUIRED_KEYS = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT")
_MAX_DIMENSION = 1000


class MazeConfig:
    """Settings ready to pass to the generator and output writer."""

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
        output_file: str,
        perfect: bool,
        seed: int | None = None
    ) -> None:
        """Store the settings, with no fixed seed unless one is given."""
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.output_file = output_file
        self.perfect = perfect
        self.seed = seed


def read_config(path: str) -> MazeConfig:
    """Read config.txt and turn its values into maze settings."""
    values = read_config_values(path)
    width = _parse_dimension(path, "WIDTH", values["WIDTH"])
    height = _parse_dimension(path, "HEIGHT", values["HEIGHT"])
    entry = _parse_coordinates(path, "ENTRY", values["ENTRY"])
    exit_cell = _parse_coordinates(path, "EXIT", values["EXIT"])
    output_file, _ = values["OUTPUT_FILE"]

    perfect_text, line_number = values["PERFECT"]
    perfect_text = perfect_text.lower()
    if perfect_text not in ("true", "false"):
        location = f"{path}:{line_number}"
        raise ValueError(f"{location}: PERFECT must be True or False.")
    perfect = perfect_text == "true"

    seed: int | None = None
    if "SEED" in values:
        seed = _parse_integer(path, "SEED", values["SEED"])

    return MazeConfig(
        width=width,
        height=height,
        entry=entry,
        exit=exit_cell,
        output_file=output_file,
        perfect=perfect,
        seed=seed
    )


def read_config_values(path: str) -> dict[str, tuple[str, int]]:
    """Read each setting as text and keep its line number for errors.

    Raise ValueError for missing keys or invalid KEY=VALUE lines.
    """
    values: dict[str, tuple[str, int]] = {}
    with open(path, encoding="utf-8") as config_file:
        for line_number, raw_line in enumerate(config_file, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue

            location = f"{path}:{line_number}"
            if "=" not in line:
                raise ValueError(f"{location}: expected KEY=VALUE.")

            key, value = line.split("=", 1)
            key = key.strip().upper()
            value = value.strip()
            if key not in _REQUIRED_KEYS and key != "SEED":
                raise ValueError(f"{location}: unknown key '{key}'.")
            if key in values:
                raise ValueError(f"{location}: {key} is repeated.")
            if not value:
                raise ValueError(f"{location}: {key} is missing a value.")
            values[key] = (value, line_number)

    for key in _REQUIRED_KEYS:
        if key not in values:
            raise ValueError(f"{path}: missing required key {key}.")
    return values


def _parse_integer(path: str, key: str, setting: tuple[str, int]) -> int:
    """Convert a setting to an integer."""
    text, line_number = setting
    try:
        return int(text)
    except ValueError:
        raise ValueError(
            f"{path}:{line_number}: {key} must be an integer."
        ) from None


def _parse_dimension(path: str, key: str, setting: tuple[str, int]) -> int:
    """Convert WIDTH or HEIGHT to an integer between 1 and the maximum."""
    number = _parse_integer(path, key, setting)
    if not 1 <= number <= _MAX_DIMENSION:
        raise ValueError(
            f"{path}:{setting[1]}: {key} must be between 1 and "
            f"{_MAX_DIMENSION}."
        )
    return number


def _parse_coordinates(
    path: str,
    key: str,
    setting: tuple[str, int]
) -> tuple[int, int]:
    """Read two integers separated by a comma."""
    text, line_number = setting
    try:
        x, y = text.split(",")
        return int(x), int(y)
    except ValueError:
        raise ValueError(f"{path}:{line_number}: {key} must be x,y.") from None
