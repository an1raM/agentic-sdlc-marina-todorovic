import pytest

from gameoflife.codec import InvalidGridError, format_grid, parse
from gameoflife.grid import Grid


def living_cells(grid):
    return {
        (row, column)
        for row in range(grid.rows)
        for column in range(grid.columns)
        if grid.is_alive(row, column)
    }


def test_engine_be_002_1_s1_given_valid_text_when_parsed_then_grid_matches():
    # GIVEN
    text = ".*.\n..*\n***"

    # WHEN
    grid = parse(text)

    # THEN
    assert grid.rows == 3
    assert grid.columns == 3
    assert living_cells(grid) == {(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)}


def test_engine_be_002_1_s2_given_3x3_grid_when_formatted_then_text_round_trips():
    # GIVEN
    grid = Grid(
        [
            [False, True, False],
            [False, False, True],
            [True, True, True],
        ]
    )

    # WHEN
    text = format_grid(grid)

    # THEN
    assert text == ".*.\n..*\n***"
    parsed = parse(text)
    assert parsed.rows == grid.rows
    assert parsed.columns == grid.columns
    assert living_cells(parsed) == {(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)}


def test_engine_be_002_1_s3_given_bad_character_when_parsed_then_invalid_error():
    # GIVEN
    text = ".*.\n.X*\n***"

    # WHEN
    with pytest.raises(InvalidGridError) as raised:
        parse(text)

    # THEN
    assert "X" in str(raised.value)


def test_engine_be_002_1_s4_given_unequal_rows_when_parsed_then_invalid_error():
    # GIVEN
    text = ".*.\n..\n***"

    # WHEN
    with pytest.raises(InvalidGridError) as raised:
        parse(text)

    # THEN
    assert "length" in str(raised.value)
