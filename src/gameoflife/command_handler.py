from gameoflife.codec import InvalidGridError
from gameoflife.grid_file_io import InvalidFileNameError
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
            self._load(parts[1])
        elif parts == ["next"]:
            self._next()
        elif len(parts) == 2 and parts[0] == "save":
            self._save(parts[1])
        else:
            self._presenter.show_error("Unknown or incomplete command")
        return True

    def _load(self, name):
        try:
            grid = self._grid_file_io.read_grid(name)
        except InvalidFileNameError as error:
            self._render_invalid_name(error)
            return
        except OSError as error:
            self._presenter.show_error(f"Cannot read grid file {name!r}: {error}")
            return
        except UnicodeDecodeError:
            self._presenter.show_error(
                f"Cannot read grid file {name!r}: text is not valid UTF-8"
            )
            return
        except InvalidGridError as error:
            self._presenter.show_error(str(error))
            return
        self.current_grid = grid
        self._presenter.show_grid(grid)

    def _next(self):
        if self.current_grid is None:
            self._presenter.show_error("No current grid loaded; load a grid first")
            return
        self.current_grid = next_generation(self.current_grid)
        self._presenter.show_grid(self.current_grid)

    def _save(self, name):
        if self.current_grid is None:
            self._presenter.show_error("No current grid loaded; load a grid first")
            return
        try:
            self._grid_file_io.write_grid(name, self.current_grid)
        except InvalidFileNameError as error:
            self._render_invalid_name(error)
            return
        except OSError as error:
            self._presenter.show_error(f"Cannot write grid file {name!r}: {error}")
            return
        self._presenter.show_saved(name)

    def _render_invalid_name(self, error):
        self._presenter.show_error(str(error))
