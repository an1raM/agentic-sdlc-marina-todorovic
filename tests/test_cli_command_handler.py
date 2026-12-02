from io import StringIO

from gameoflife.command_handler import CommandHandler
from gameoflife.grid_file_io import GridFileIO
from gameoflife.presenter import TerminalPresenter


def living_cells(grid):
    return {
        (row, column)
        for row in range(grid.rows)
        for column in range(grid.columns)
        if grid.is_alive(row, column)
    }


def test_cli_be_001_1_s1_given_bare_name_when_loaded_then_grid_is_current(tmp_path):
    # GIVEN
    text = ".*.\n..*\n***"
    (tmp_path / "glider.txt").write_text(text)
    handler = CommandHandler(GridFileIO(tmp_path), TerminalPresenter(StringIO()))

    # WHEN
    handler.handle("load glider.txt")

    # THEN
    assert handler.current_grid.rows == 3
    assert handler.current_grid.columns == 3
    assert living_cells(handler.current_grid) == {
        (0, 1),
        (1, 2),
        (2, 0),
        (2, 1),
        (2, 2),
    }


def test_cli_be_001_1_s2_given_quit_or_eof_when_handled_then_session_ends(tmp_path):
    # GIVEN
    handler = CommandHandler(GridFileIO(tmp_path), TerminalPresenter(StringIO()))

    # WHEN
    quit_result = handler.handle("quit")
    eof_result = handler.handle(None)

    # THEN
    assert quit_result is False
    assert eof_result is False
