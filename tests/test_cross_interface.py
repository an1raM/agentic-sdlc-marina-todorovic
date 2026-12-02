"""ENGINE-STORY-001-S5: same input produces same result across interfaces."""

import html
import io
import re

from gameoflife.cli import run_session
from gameoflife.codec import format_grid, parse
from gameoflife.rules import next_generation
from gameoflife.web import create_app

BLINKER = ".....\n..*..\n..*..\n..*..\n....."
EDGE_CELLS = "*....\n*....\n*....\n.....\n....."
PROMPT = "> "


def _cli_next(grids_dir, name):
    commands = io.StringIO(f"load {name}\nnext\nquit\n")
    output = io.StringIO()
    run_session(commands, output, grids_dir)
    # output is "> <loaded>\n> <next>\n> "
    return output.getvalue().split(PROMPT)[2].strip()


def _web_next(client, name):
    load_page = client.post("/load", data={"name": name}).get_data(as_text=True)
    loaded_grid = _grid_from_page(load_page)
    next_page = client.post("/next", data={"grid": loaded_grid}).get_data(as_text=True)
    return _grid_from_page(next_page)


def _grid_from_page(page_html):
    match = re.search(r'<pre id="grid">(.*?)</pre>', page_html, re.DOTALL)
    return html.unescape(match.group(1))


def test_engine_story_001_s5_given_same_grid_when_next_across_interfaces_then_same(
    tmp_path,
):
    # GIVEN the same valid grid is available to the CLI and the Web UI
    app = create_app(tmp_path)
    client = app.test_client()

    for name, grid_text in (("blinker.txt", BLINKER), ("edge.txt", EDGE_CELLS)):
        (tmp_path / name).write_text(grid_text)

        # WHEN the player requests the next generation through each interface
        cli_result = _cli_next(tmp_path, name)
        web_result = _web_next(client, name)

        # THEN both interfaces present the same resulting grid
        expected = format_grid(next_generation(parse(grid_text)))
        assert cli_result == web_result == expected
