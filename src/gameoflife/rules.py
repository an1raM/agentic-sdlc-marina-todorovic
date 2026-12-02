from gameoflife.grid import Grid

NEIGHBOUR_OFFSETS = [
    (row_offset, column_offset)
    for row_offset in (-1, 0, 1)
    for column_offset in (-1, 0, 1)
    if (row_offset, column_offset) != (0, 0)
]


def _count_neighbours(grid, row, column):
    return sum(
        1
        for row_offset, column_offset in NEIGHBOUR_OFFSETS
        if 0 <= row + row_offset < grid.rows
        and 0 <= column + column_offset < grid.columns
        and grid.is_alive(row + row_offset, column + column_offset)
    )


def next_generation(grid):
    cells = []
    for row in range(grid.rows):
        new_row = []
        for column in range(grid.columns):
            neighbours = _count_neighbours(grid, row, column)
            alive = grid.is_alive(row, column)
            new_row.append(neighbours == 3 or (alive and neighbours == 2))
        cells.append(new_row)
    return Grid(cells)
