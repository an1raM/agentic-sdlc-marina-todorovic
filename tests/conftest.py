import pytest


@pytest.fixture
def living_cells():
    def _living_cells(grid):
        return {
            (row, column)
            for row in range(grid.rows)
            for column in range(grid.columns)
            if grid.is_alive(row, column)
        }

    return _living_cells
