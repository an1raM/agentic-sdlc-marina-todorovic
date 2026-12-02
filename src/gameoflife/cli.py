import sys
from pathlib import Path

from gameoflife.command_handler import CommandHandler
from gameoflife.grid_file_io import GridFileIO
from gameoflife.presenter import TerminalPresenter

DEFAULT_GRIDS_DIR = Path("grids")


def _read_command(input_stream, presenter):
    presenter.prompt()
    line = input_stream.readline()
    if line == "":
        return None
    return line.strip()


def run_session(input_stream, output_stream, grids_dir):
    presenter = TerminalPresenter(output_stream)
    handler = CommandHandler(GridFileIO(grids_dir), presenter)
    while handler.handle(_read_command(input_stream, presenter)):
        pass
    return 0


def main():
    return run_session(sys.stdin, sys.stdout, DEFAULT_GRIDS_DIR)


if __name__ == "__main__":
    raise SystemExit(main())
