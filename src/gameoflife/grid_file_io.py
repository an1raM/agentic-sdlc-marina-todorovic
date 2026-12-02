from pathlib import Path

from gameoflife.codec import parse


class GridFileIO:
    """Reads and writes plain-text grid files inside a grids folder."""

    def __init__(self, directory):
        self._directory = Path(directory)

    def read_grid(self, name):
        text = (self._directory / name).read_text(encoding="utf-8")
        return parse(text)
