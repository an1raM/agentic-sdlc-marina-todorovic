"""Flask Web UI backend (ADR-004, ADR-005, ADR-008).

Serves a server-rendered, stateless Web UI; reuses the shared Game Engine
codec and rules and the Grid File I/O for ``grids/``. No JavaScript.
"""

import os
from pathlib import Path

from flask import Flask, render_template

from gameoflife.grid_file_io import GridFileIO

DEFAULT_GRIDS_DIR = Path(os.environ.get("GRIDS_DIR", "grids"))


def render_page(grid, error=None):
    """Render the single Web UI page with ``grid`` text and optional ``error``."""
    return render_template("page.html", grid=grid, error=error)


def create_app(grids_dir):
    """Create the Flask application serving grids from ``grids_dir``."""
    app = Flask(__name__)
    app.grid_file_io = GridFileIO(grids_dir)

    @app.get("/")
    def index():
        return render_page(grid="")

    return app


def main():
    app = create_app(DEFAULT_GRIDS_DIR)
    # Bind all interfaces inside the container; ADR-007 requires 0.0.0.0:8000.
    app.run(host="0.0.0.0", port=8000, debug=False)  # nosec B104


if __name__ == "__main__":
    main()
