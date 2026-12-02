from gameoflife.codec import format_grid


class TerminalPresenter:
    """Renders grids and prompts in the terminal."""

    def __init__(self, output):
        self._output = output

    def show_grid(self, grid):
        self._output.write(format_grid(grid) + "\n")
        self._output.flush()

    def prompt(self):
        self._output.write("> ")
        self._output.flush()
