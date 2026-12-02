import sys
from io import StringIO

import pytest

from gameoflife.cli import main, run_session


def test_cli_story_001_s1_given_blinker_when_loaded_then_grid_output_matches(tmp_path):
    # GIVEN
    text = ".....\n..*..\n..*..\n..*..\n....."
    (tmp_path / "blinker.txt").write_text(text)
    commands = StringIO("load blinker.txt\nquit\n")
    output = StringIO()

    # WHEN
    exit_code = run_session(commands, output, tmp_path)

    # THEN
    assert exit_code == 0
    assert text in output.getvalue()


def test_cli_story_001_s2_given_quit_or_eof_when_run_then_exit_code_zero(monkeypatch):
    # GIVEN
    monkeypatch.setattr(sys, "stdout", StringIO())
    monkeypatch.setattr(sys, "stdin", StringIO("quit\n"))

    # WHEN
    quit_exit_code = main()

    monkeypatch.setattr(sys, "stdin", StringIO(""))
    eof_exit_code = main()

    # THEN
    assert quit_exit_code == 0
    assert eof_exit_code == 0


def test_cli_story_002_s1_given_loaded_blinker_when_next_then_next_grid_is_printed(
    tmp_path,
):
    # GIVEN
    blinker = ".....\n..*..\n..*..\n..*..\n....."
    (tmp_path / "blinker.txt").write_text(blinker)
    commands = StringIO("load blinker.txt\nnext\nquit\n")
    output = StringIO()

    # WHEN
    exit_code = run_session(commands, output, tmp_path)

    # THEN
    next_grid = ".....\n.....\n.***.\n.....\n....."
    assert exit_code == 0
    assert blinker in output.getvalue()
    assert next_grid in output.getvalue()
    assert [path.name for path in tmp_path.iterdir()] == ["blinker.txt"]
    assert (tmp_path / "blinker.txt").read_text() == blinker


@pytest.mark.parametrize("name", ["../secret.txt", "..\\secret.txt"])
def test_cli_story_004_s1_given_path_separator_when_load_then_error_and_continue(
    tmp_path, name
):
    # GIVEN
    secret_text = ".*.\n..*\n***"
    (tmp_path / "secret.txt").write_text(secret_text)
    grids = tmp_path / "grids"
    grids.mkdir()
    commands = StringIO(f"load {name}\nquit\n")
    output = StringIO()

    # WHEN
    exit_code = run_session(commands, output, grids)

    # THEN
    rendered = output.getvalue()
    assert exit_code == 0
    assert "Error" in rendered
    assert name in rendered
    assert secret_text not in rendered


def test_cli_story_003_s1_given_current_grid_when_save_then_file_and_confirmation(
    tmp_path,
):
    # GIVEN
    text = ".*.\n..*\n***"
    (tmp_path / "glider.txt").write_text(text)
    commands = StringIO("load glider.txt\nsave saved.txt\nquit\n")
    output = StringIO()

    # WHEN
    exit_code = run_session(commands, output, tmp_path)

    # THEN
    assert exit_code == 0
    assert (tmp_path / "saved.txt").read_text() == text
    assert "Saved saved.txt" in output.getvalue()
    assert (tmp_path / "glider.txt").read_text() == text


def test_cli_story_003_s2_given_existing_file_when_save_then_overwritten(
    tmp_path,
):
    # GIVEN
    text = ".*.\n..*\n***"
    (tmp_path / "glider.txt").write_text(text)
    (tmp_path / "saved.txt").write_text("old saved grid\n")
    commands = StringIO("load glider.txt\nsave saved.txt\nquit\n")
    output = StringIO()

    # WHEN
    exit_code = run_session(commands, output, tmp_path)

    # THEN
    assert exit_code == 0
    assert (tmp_path / "saved.txt").read_text() == text
    assert "Saved saved.txt" in output.getvalue()
    assert (tmp_path / "glider.txt").read_text() == text


def test_cli_story_004_s2_given_missing_file_when_load_then_error_and_continues(
    tmp_path,
):
    # GIVEN
    grids = tmp_path / "grids"
    grids.mkdir()
    commands = StringIO("load missing.txt\nquit\n")
    output = StringIO()

    # WHEN
    exit_code = run_session(commands, output, grids)

    # THEN
    assert exit_code == 0
    assert "Error" in output.getvalue()
    assert "missing.txt" in output.getvalue()
    assert output.getvalue().endswith("> ")


def test_cli_story_004_s3_given_invalid_file_when_load_then_error_and_continues(
    tmp_path,
):
    # GIVEN
    (tmp_path / "invalid.txt").write_text(".*.\n.X*\n***")
    commands = StringIO("load invalid.txt\nquit\n")
    output = StringIO()

    # WHEN
    exit_code = run_session(commands, output, tmp_path)

    # THEN
    assert exit_code == 0
    assert "Error" in output.getvalue()
    assert "X" in output.getvalue()
    assert "***" not in output.getvalue()
    assert output.getvalue().endswith("> ")


def test_cli_story_004_s4_given_unknown_or_incomplete_when_entered_then_continues(
    tmp_path,
):
    # GIVEN
    commands = StringIO("foo\nload\nsave\nnext extra\nquit\n")
    output = StringIO()

    # WHEN
    exit_code = run_session(commands, output, tmp_path)

    # THEN
    rendered = output.getvalue()
    assert exit_code == 0
    assert rendered.count("Error") == 4
    assert "Saved" not in rendered
    assert rendered.endswith("> ")


def test_cli_story_004_s5_given_no_current_grid_when_next_or_save_then_error(
    tmp_path,
):
    # GIVEN
    commands = StringIO("next\nsave saved.txt\nquit\n")
    output = StringIO()

    # WHEN
    exit_code = run_session(commands, output, tmp_path)

    # THEN
    rendered = output.getvalue()
    assert exit_code == 0
    assert rendered.count("Error") == 2
    assert "Saved" not in rendered
    assert not (tmp_path / "saved.txt").exists()
    assert rendered.endswith("> ")


def test_cli_story_004_s3_given_empty_grid_file_when_load_then_error_continues(
    tmp_path,
):
    # GIVEN
    (tmp_path / "empty.txt").write_text("")
    commands = StringIO("load empty.txt\nquit\n")
    output = StringIO()

    # WHEN
    exit_code = run_session(commands, output, tmp_path)

    # THEN
    assert exit_code == 0
    assert "Error" in output.getvalue()
    assert "Grid must contain at least one cell" in output.getvalue()
    assert output.getvalue().endswith("> ")


def test_cli_story_004_given_loaded_blinker_when_save_dot_then_error_and_quit(
    tmp_path,
):
    # GIVEN
    (tmp_path / "blinker.txt").write_text(".....\n..*..\n..*..\n..*..\n.....\n")
    commands_text = "load blinker.txt\nsave .\nquit\n"
    commands = StringIO(commands_text)
    output = StringIO()

    # WHEN
    exit_code = run_session(commands, output, tmp_path)

    # THEN
    rendered = output.getvalue()
    assert any("Error:" in line for line in rendered.splitlines())
    assert exit_code == 0
    assert commands.tell() == len(commands_text)
