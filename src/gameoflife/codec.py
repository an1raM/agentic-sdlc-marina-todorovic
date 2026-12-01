from gameoflife.grid import Grid

LIVING = "*"
DEAD = "."


def parse(text):
    cells = [[symbol == LIVING for symbol in line] for line in text.splitlines()]
    return Grid(cells)


def format_grid(grid):
    return "\n".join(
        "".join(
            LIVING if grid.is_alive(row, column) else DEAD
            for column in range(grid.columns)
        )
        for row in range(grid.rows)
    )
