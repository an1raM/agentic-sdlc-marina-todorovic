"""Flask Web UI backend (ADR-004, ADR-005, ADR-008).

Serves a server-rendered, stateless Web UI; reuses the shared Game Engine
codec and rules and the Grid File I/O for ``grids/``. No JavaScript.
"""

import os
import re
from pathlib import Path

from flask import Flask, render_template, request

from gameoflife.codec import InvalidGridError, parse
from gameoflife.engine_adapter import next_generation_text, validate_grid_text
from gameoflife.grid_file_io import GridFileIO, InvalidFileNameError

DEFAULT_GRIDS_DIR = Path(os.environ.get("GRIDS_DIR", "grids"))

# ADR-006: Web UI file names match ^[A-Za-z0-9_-]+\.txt$
FILE_NAME_PATTERN = re.compile(r"^[A-Za-z0-9_-]+\.txt$")
FILE_NAME_RULE = r"^[A-Za-z0-9_-]+\.txt$"


def validate_file_name(name):
    """Reject file names that do not match the ADR-006 rule before file access.

    One shared check for Web UI load and save; raises InvalidFileNameError.
    """
    if not name or not FILE_NAME_PATTERN.fullmatch(name):
        raise InvalidFileNameError(
            f"Invalid grid file name {name!r}; name must match {FILE_NAME_RULE}"
        )


def render_page(grid, error=None, message=None):
    """Render the single Web UI page with grid text, error and confirmation."""
    return render_template("page.html", grid=grid, error=error, message=message)


def create_app(grids_dir):
    """Create the Flask application serving grids from ``grids_dir``."""
    app = Flask(__name__)
    grid_file_io = GridFileIO(grids_dir)

    @app.get("/")
    def index():
        return render_page(grid="")

    @app.post("/load")
    def load():
        name = request.form.get("name", "")
        try:
            validate_file_name(name)
        except InvalidFileNameError as error:
            return render_page(grid="", error=str(error))
        try:
            grid_text = grid_file_io.read_text(name)
        except OSError as error:
            return render_page(
                grid="", error=f"Cannot read grid file {name!r}: {error}"
            )
        except UnicodeDecodeError:
            return render_page(
                grid="", error=f"Cannot read grid file {name!r}: not valid UTF-8"
            )
        try:
            canonical = validate_grid_text(grid_text)
        except InvalidGridError as error:
            return render_page(grid="", error=str(error))
        return render_page(grid=canonical)

    @app.post("/next")
    def next_gen():
        grid_text = request.form.get("grid", "")
        try:
            next_text = next_generation_text(grid_text)
        except InvalidGridError as error:
            return render_page(grid=grid_text, error=str(error))
        return render_page(grid=next_text)

    @app.post("/save")
    def save():
        name = request.form.get("name", "")
        grid_text = request.form.get("grid", "")
        try:
            validate_file_name(name)
        except InvalidFileNameError as error:
            return render_page(grid=grid_text, error=str(error))
        try:
            canonical = validate_grid_text(grid_text)
        except InvalidGridError as error:
            return render_page(grid=grid_text, error=str(error))
        try:
            grid_file_io.write_grid(name, parse(canonical))
        except OSError as error:
            return render_page(
                grid=grid_text, error=f"Cannot write grid file {name!r}: {error}"
            )
        return render_page(grid=canonical, message=f"Saved {name}")

    return app


def main():
    app = create_app(DEFAULT_GRIDS_DIR)
    # Bind all interfaces inside the container; ADR-007 requires 0.0.0.0:8000.
    app.run(host="0.0.0.0", port=8000, debug=False)  # nosec B104


if __name__ == "__main__":
    main()
