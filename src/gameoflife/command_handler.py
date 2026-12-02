from gameoflife.rules import next_generation


class CommandHandler:
    """Interprets CLI commands and keeps the current grid for the session."""

    def __init__(self, grid_file_io, presenter):
        self._grid_file_io = grid_file_io
        self._presenter = presenter
        self.current_grid = None

    def handle(self, command):
        if command is None:
            return False
        parts = command.split()
        if parts == ["quit"]:
            return False
        if len(parts) == 2 and parts[0] == "load":
            grid = self._grid_file_io.read_grid(parts[1])
            self.current_grid = grid
            self._presenter.show_grid(grid)
        if parts == ["next"]:
            self._next()
        return True

    def _next(self):
        if self.current_grid is None:
            return
        self.current_grid = next_generation(self.current_grid)
        self._presenter.show_grid(self.current_grid)
