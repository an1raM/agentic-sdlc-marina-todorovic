# Game of Life Kata

![CI](https://github.com/an1raM/agentic-sdlc-marina-todorovic/actions/workflows/ci.yml/badge.svg)

Conway's Game of Life on a fixed-size grid, with a **command-line interface** and a
**Web UI** that share one rules engine. Grids are plain-text files. Everything runs
in Docker. The project was built test-first with a set of AI agents (architecture,
requirements, CI/CD, TDD/BDD and Git) as part of the course *Agentic SDLC: Building a
Software Factory*.

**Documentation:** <https://an1ram.github.io/agentic-sdlc-marina-todorovic/>

## Quick start

You only need Docker.

```bash
docker build -t kata-tests .

# Web UI on http://localhost:8000
docker run --rm -p 8000:8000 kata-tests

# Interactive command line
docker run --rm -it kata-tests python -m gameoflife.cli

# Run the test suite
docker run --rm kata-tests pytest tests/
```

The image contains two sample grids, `blinker.txt` and `glider.txt`. Grids you save
inside a container are lost when it stops. To keep them, mount a folder (this also
lets you add your own grids):

```bash
docker run --rm -it --user "$(id -u):$(id -g)" -v "$PWD/grids:/app/grids" \
  kata-tests python -m gameoflife.cli
```

## Grid files

A grid is a text file with one row per line: `*` is a living cell, `.` is a dead
cell, and all rows have the same length.

```text
.....
..*..
..*..
..*..
.....
```

The grid has a fixed size. Cells outside it are dead and the grid does not wrap
around, so patterns that reach an edge are clipped. A glider therefore travels
across a large grid but is squashed into a block on a very small one.

## Using the CLI

| Command | Effect |
|---|---|
| `load <name>` | Load `grids/<name>` and show it, for example `load glider.txt` |
| `next` | Replace the current grid with its next generation and show it |
| `save <name>` | Write the current grid to `grids/<name>`, overwriting without asking |
| `quit` | End the session (end of input does the same) |

```text
> load blinker.txt
.....
..*..
..*..
..*..
.....
> next
.....
.....
.***.
.....
.....
> save blinker-gen1.txt
Saved blinker-gen1.txt
> quit
```

Errors (missing file, invalid grid, name with a path separator, unknown command,
`next` or `save` without a loaded grid) show an `Error:` line and the session continues.

## Using the Web UI

Open `http://localhost:8000`. The page has three forms: **Load** a grid by file name,
**Next** to compute the next generation of the grid in the text box, and **Save** the
grid in the text box under a file name. The page is server-rendered without
JavaScript, and the server keeps no state: the grid travels in the form fields. File
names must match `[A-Za-z0-9_-]+.txt`, and only the `grids/` folder is ever accessed.
Errors are shown as a message on the page.

## Architecture

The design follows arc42 and is documented in
[docs/architecture](docs/architecture/01-introduction-and-goals.md). In short:

- **Game Engine** (`grid`, `codec`, `rules`): a library without any I/O. It parses
  and formats grid text and computes the next generation.
- **CLI** (`cli`, `command_handler`, `grid_file_io`, `presenter`): the interactive
  session.
- **Web UI** (`web`, `engine_adapter`, `templates/`): a Flask application.
- Both interfaces use the same engine, so the same grid gives the same result in
  the CLI and the Web UI. A test and a Docker run verify this.

Decisions are recorded as ADR-001 to ADR-009 in
[the decision log](docs/architecture/09-architecture-decisions.md). The
[user stories](docs/user-stories/README.md) describe every scenario that the tests
cover.

## Project structure

```text
src/gameoflife/     engine, CLI and Web UI
tests/              pytest suite (one test per scenario, names carry the story ID)
grids/              sample grids copied into the Docker image
docs/               arc42 architecture, user stories and the Sphinx site
.opencode/agents/   the five AI agents used to build the project
.github/workflows/  CI (build and test in Docker) and documentation deployment
scripts/hooks/      commit-message and Docker test hooks for pre-commit
```

## Development

- Work is driven by user stories and developed test-first (red, green, refactor),
  with a commit for every green step that references the story or scenario ID.
- Commits use the format `#<issue> <type>(<scope>): <description>`; pre-commit runs
  black, isort, ruff, bandit, detect-secrets and the Docker tests.
- GitHub Actions builds the image and runs the tests for every change to the code.
- The documentation site is built with Sphinx and deployed to GitHub Pages from `main`.

To build the site locally:

```bash
pip install -r docs/requirements.txt
sed 's#](docs/#](#g' README.md > docs/README.md
python -m sphinx -b html docs docs/_build/html
```

## Known limitations

- Fixed-size grid with dead cells outside, no wrapping (see ADR-003).
- The Web UI uses Flask's built-in server, which is fine for local use but not meant
  for production. Error pages are returned with HTTP status 200.

## Author

Marina Todorovic ([an1raM](https://github.com/an1raM)) - Agentic SDLC Software Factory course, Module 6 final project.

## License

Released under the MIT License. See the `LICENSE` file.
