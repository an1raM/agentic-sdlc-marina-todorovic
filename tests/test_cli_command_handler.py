from io import StringIO

from gameoflife.codec import parse
from gameoflife.command_handler import CommandHandler
from gameoflife.grid_file_io import GridFileIO
from gameoflife.presenter import TerminalPresenter


def test_cli_be_001_1_s1_given_bare_name_when_loaded_then_grid_is_current(
    tmp_path, living_cells
):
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


def test_cli_be_002_1_s1_given_current_grid_when_next_then_next_is_current(
    monkeypatch, living_cells, tmp_path
):
    # GIVEN
    output = StringIO()
    handler = CommandHandler(GridFileIO(tmp_path), TerminalPresenter(output))
    handler.current_grid = parse(".....\n..*..\n..*..\n..*..\n.....")

    def fail_on_read(*args, **kwargs):
        raise AssertionError("unexpected file read")

    monkeypatch.setattr(GridFileIO, "read_grid", fail_on_read)
    files_before = list(tmp_path.iterdir())

    # WHEN
    result = handler.handle("next")

    # THEN
    assert result is True
    assert output.getvalue() == ".....\n.....\n.***.\n.....\n.....\n"
    assert living_cells(handler.current_grid) == {(2, 1), (2, 2), (2, 3)}
    assert list(tmp_path.iterdir()) == files_before


def test_cli_be_003_1_s1_given_current_grid_when_save_then_written_to_grids(
    tmp_path, living_cells
):
    # GIVEN
    text = ".*.\n..*\n***"
    handler = CommandHandler(GridFileIO(tmp_path), TerminalPresenter(StringIO()))
    handler.current_grid = parse(text)

    # WHEN
    result = handler.handle("save saved.txt")

    # THEN
    assert result is True
    assert (tmp_path / "saved.txt").read_text() == text
    assert handler.current_grid.rows == 3
    assert handler.current_grid.columns == 3
    assert living_cells(handler.current_grid) == {
        (0, 1),
        (1, 2),
        (2, 0),
        (2, 1),
        (2, 2),
    }


def test_cli_be_003_1_s2_given_existing_file_when_save_then_overwritten_silently(
    tmp_path, living_cells
):
    # GIVEN
    text = ".*.\n..*\n***"
    target = tmp_path / "saved.txt"
    target.write_text("previous contents\n")
    handler = CommandHandler(GridFileIO(tmp_path), TerminalPresenter(StringIO()))
    handler.current_grid = parse(text)

    # WHEN
    result = handler.handle("save saved.txt")

    # THEN
    assert result is True
    assert target.read_text() == text
    assert handler.current_grid.rows == 3
    assert handler.current_grid.columns == 3
    assert living_cells(handler.current_grid) == {
        (0, 1),
        (1, 2),
        (2, 0),
        (2, 1),
        (2, 2),
    }


def test_cli_story_004_s1_given_save_with_separator_when_save_then_rejected_no_write(
    tmp_path,
):
    # GIVEN
    output = StringIO()
    grids = tmp_path / "grids"
    grids.mkdir()
    handler = CommandHandler(GridFileIO(grids), TerminalPresenter(output))
    handler.current_grid = parse(".*.\n..*\n***")

    # WHEN
    result = handler.handle("save ../x")

    # THEN
    assert result is True
    assert "Error" in output.getvalue()
    assert "../x" in output.getvalue()
    assert list(grids.iterdir()) == []
    assert not (tmp_path / "x").exists()


def test_cli_be_004_1_s2_given_missing_file_when_load_then_failed_and_active(tmp_path):
    # GIVEN
    grids = tmp_path / "grids"
    grids.mkdir()
    output = StringIO()
    handler = CommandHandler(GridFileIO(grids), TerminalPresenter(output))

    # WHEN
    result = handler.handle("load missing.txt")

    # THEN
    assert result is True
    assert handler.current_grid is None
    assert "Error" in output.getvalue()
    assert "missing.txt" in output.getvalue()
    assert handler.handle("quit") is False


def test_cli_be_004_1_s2_given_undecodable_file_when_load_then_active(tmp_path):
    # GIVEN
    (tmp_path / "undecodable.txt").write_bytes(b"\xff")
    output = StringIO()
    handler = CommandHandler(GridFileIO(tmp_path), TerminalPresenter(output))

    # WHEN
    result = handler.handle("load undecodable.txt")

    # THEN
    assert result is True
    assert handler.current_grid is None
    assert "Error" in output.getvalue()
    assert "undecodable.txt" in output.getvalue()
    assert handler.handle("quit") is False
