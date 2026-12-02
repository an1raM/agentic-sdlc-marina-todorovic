from io import StringIO

from gameoflife.codec import parse
from gameoflife.presenter import TerminalPresenter


def test_cli_fe_001_1_s1_given_loaded_grid_when_presented_then_headerless_text():
    # GIVEN
    text = ".*.\n..*\n***"
    output = StringIO()
    presenter = TerminalPresenter(output)

    # WHEN
    presenter.show_grid(parse(text))

    # THEN
    assert output.getvalue() == ".*.\n..*\n***\n"


def test_cli_fe_002_1_s1_given_next_grid_when_presented_then_headerless_text():
    # GIVEN
    text = ".....\n.....\n.***.\n.....\n....."
    output = StringIO()
    presenter = TerminalPresenter(output)

    # WHEN
    presenter.show_grid(parse(text))

    # THEN
    assert output.getvalue() == text + "\n"


def test_cli_fe_003_1_s1_given_saved_grid_when_rendered_then_confirmation():
    # GIVEN
    output = StringIO()
    presenter = TerminalPresenter(output)

    # WHEN
    presenter.show_saved("saved.txt")

    # THEN
    assert output.getvalue() == "Saved saved.txt\n"


def test_cli_fe_004_1_s1_given_failure_when_rendered_then_clear_error():
    # GIVEN
    output = StringIO()
    presenter = TerminalPresenter(output)

    # WHEN
    presenter.show_error("unknown command")
    presenter.prompt()

    # THEN
    assert output.getvalue() == "Error: unknown command\n> "
