from gameoflife.grid import Grid

LIVING = "*"


def parse(text):
    cells = [[symbol == LIVING for symbol in line] for line in text.splitlines()]
    return Grid(cells)
