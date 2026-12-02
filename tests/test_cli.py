from io import StringIO

from gameoflife.cli import run_session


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
