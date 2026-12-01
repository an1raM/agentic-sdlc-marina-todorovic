from gameoflife.codec import parse


def test_engine_be_002_1_s1_given_valid_text_when_parsed_then_grid_matches():
    # GIVEN
    text = ".*.\n..*\n***"

    # WHEN
    grid = parse(text)

    # THEN
    assert grid.rows == 3
    assert grid.columns == 3
    living = {
        (row, column)
        for row in range(grid.rows)
        for column in range(grid.columns)
        if grid.is_alive(row, column)
    }
    assert living == {(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)}
