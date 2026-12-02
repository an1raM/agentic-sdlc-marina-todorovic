from pathlib import Path

from gameoflife.codec import format_grid, parse


class InvalidFileNameError(ValueError):
    """Raised when a grid file name is not allowed."""


class GridFileIO:
    """Reads and writes plain-text grid files inside a grids folder."""

    def __init__(self, directory):
        self._directory = Path(directory)

    def read_grid(self, name):
        return parse(self.read_text(name))

    def read_text(self, name):
        return self._resolve(name).read_text(encoding="utf-8")

    def write_grid(self, name, grid):
        self._resolve(name).write_text(format_grid(grid), encoding="utf-8")

    def _resolve(self, name):
        if "/" in name or "\\" in name:
            raise InvalidFileNameError(
                "Invalid grid file name " + name + "; path separators are not allowed"
            )
        return self._directory / name
