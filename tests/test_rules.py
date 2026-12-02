import builtins
import time

from gameoflife.grid import Grid
from gameoflife.rules import next_generation


def living_cells(grid):
    return {
        (row, column)
        for row in range(grid.rows)
        for column in range(grid.columns)
        if grid.is_alive(row, column)
    }


def test_engine_be_001_1_s1_given_mixed_cells_when_next_then_rules_apply():
    # GIVEN
    cells = [[False] * 8 for _ in range(8)]
    for row, column in [
        (1, 1),
        (1, 2),
        (2, 1),
        (2, 2),
        (4, 4),
        (4, 5),
        (4, 6),
    ]:
        cells[row][column] = True
    grid = Grid(cells)

    # WHEN
    from gameoflife.rules import next_generation

    next_grid = next_generation(grid)

    # THEN
    assert living_cells(next_grid) == {
        (1, 1),
        (1, 2),
        (2, 1),
        (2, 2),
        (3, 5),
        (4, 5),
        (5, 5),
    }


def test_engine_be_001_1_s2_given_corner_cells_when_next_then_no_wrap():
    # GIVEN
    cells = [[False] * 5 for _ in range(5)]
    for row, column in [(0, 0), (0, 4), (4, 0)]:
        cells[row][column] = True
    grid = Grid(cells)

    # WHEN
    from gameoflife.rules import next_generation

    next_grid = next_generation(grid)

    # THEN
    assert living_cells(next_grid) == set()
    assert (next_grid.rows, next_grid.columns) == (5, 5)
    assert not next_grid.is_alive(4, 4)


def test_engine_be_001_1_s3_given_valid_grid_when_next_then_no_io(monkeypatch):
    # GIVEN
    grid = Grid(
        [
            [False, True, False],
            [False, True, False],
            [False, True, False],
        ]
    )

    def fail_on_open(*args, **kwargs):
        raise AssertionError("unexpected file I/O")

    def fail_on_print(*args, **kwargs):
        raise AssertionError("unexpected terminal I/O")

    monkeypatch.setattr(builtins, "open", fail_on_open)
    monkeypatch.setattr(builtins, "print", fail_on_print)

    # WHEN
    next_grid = next_generation(grid)

    # THEN
    assert living_cells(next_grid) == {(1, 0), (1, 1), (1, 2)}


def test_engine_be_001_1_s4_given_100x100_grid_when_next_then_under_one_second():
    # GIVEN
    cells = [[False] * 100 for _ in range(100)]
    for row, column in [(10, 10), (10, 11), (11, 10), (11, 11)]:
        cells[row][column] = True
    grid = Grid(cells)

    # WHEN
    start = time.perf_counter()
    next_grid = next_generation(grid)
    elapsed = time.perf_counter() - start

    # THEN
    assert elapsed < 1.0
    assert (next_grid.rows, next_grid.columns) == (100, 100)
    assert living_cells(next_grid) == {(10, 10), (10, 11), (11, 10), (11, 11)}


def test_engine_story_001_s1_given_blinker_when_next_then_vertical():
    # GIVEN
    cells = [[False] * 5 for _ in range(5)]
    for row, column in [(2, 1), (2, 2), (2, 3)]:
        cells[row][column] = True
    grid = Grid(cells)

    # WHEN
    next_grid = next_generation(grid)

    # THEN
    assert living_cells(next_grid) == {(1, 2), (2, 2), (3, 2)}


def test_engine_story_001_s2_given_dead_cell_with_3_nbrs_when_next_then_born():
    # GIVEN
    cells = [[False] * 3 for _ in range(3)]
    for row, column in [(0, 0), (0, 1), (1, 0)]:
        cells[row][column] = True
    grid = Grid(cells)

    # WHEN
    next_grid = next_generation(grid)

    # THEN
    assert next_grid.is_alive(1, 1)


def test_engine_story_001_s3_given_dead_and_live_cells_when_next_then_deaths():
    # GIVEN
    cells = [[False] * 8 for _ in range(8)]
    for row, column in [
        (0, 0),
        (1, 2),
        (2, 1),
        (2, 2),
        (2, 3),
        (3, 2),
        (4, 4),
        (4, 5),
        (5, 0),
        (5, 1),
        (5, 2),
        (6, 0),
    ]:
        cells[row][column] = True
    grid = Grid(cells)

    # WHEN
    next_grid = next_generation(grid)

    # THEN
    assert not next_grid.is_alive(0, 0)
    assert not next_grid.is_alive(2, 2)
    assert not next_grid.is_alive(5, 5)
    assert not next_grid.is_alive(6, 1)


def test_engine_story_001_s4_given_edge_blinker_when_next_then_no_wrap():
    # GIVEN
    cells = [[False] * 5 for _ in range(5)]
    for row in (1, 2, 3):
        cells[row][0] = True
    grid = Grid(cells)

    # WHEN
    next_grid = next_generation(grid)

    # THEN
    assert living_cells(next_grid) == {(2, 0), (2, 1)}
    assert not next_grid.is_alive(2, 4)
    assert (next_grid.rows, next_grid.columns) == (5, 5)
