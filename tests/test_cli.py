import sys
from io import StringIO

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
