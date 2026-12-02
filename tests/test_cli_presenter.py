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
