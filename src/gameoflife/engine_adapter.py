"""Flask Engine Adapter (docs/architecture/05-building-block-view.md §5.3.3).

Thin bridge between the HTTP Request Handler and the shared, I/O-free Game
Engine: grid text in, grid text or clear error out. Reuses the shared Grid
Text Codec and Rules Engine; performs no file, terminal or HTTP I/O.
"""

from gameoflife.codec import format_grid, parse
from gameoflife.rules import next_generation


def validate_grid_text(grid_text):
    """Validate grid text with the shared codec; return canonical grid text.

    Raises gameoflife.codec.InvalidGridError on format violations.
    """
    return format_grid(parse(grid_text))


def next_generation_text(grid_text):
    """Validate grid text and return next-generation grid text.

    Parses with the shared Grid Text Codec, computes the next generation with
    the shared Rules Engine and formats the result as grid text. No file I/O.
    Raises gameoflife.codec.InvalidGridError on invalid input.
    """
    return format_grid(next_generation(parse(grid_text)))
