from gameoflife.grid import Grid

LIVING = "*"
DEAD = "."


class InvalidGridError(ValueError):
    """Raised when grid text violates the agreed plain-text format."""


def _validate(lines):
    for line in lines:
        for symbol in line:
            if symbol not in (LIVING, DEAD):
                raise InvalidGridError(
                    f"Disallowed grid character {symbol!r}; use only '*' and '.'"
                )
    row_lengths = {len(line) for line in lines}
    if len(row_lengths) > 1:
        raise InvalidGridError("All grid rows must have the same length")


def parse(text):
    lines = text.splitlines()
    _validate(lines)
    if not any(lines):
        raise InvalidGridError("Grid must contain at least one cell")
    cells = [[symbol == LIVING for symbol in line] for line in lines]
    return Grid(cells)


def format_grid(grid):
    return "\n".join(
        "".join(
            LIVING if grid.is_alive(row, column) else DEAD
            for column in range(grid.columns)
        )
        for row in range(grid.rows)
    )
