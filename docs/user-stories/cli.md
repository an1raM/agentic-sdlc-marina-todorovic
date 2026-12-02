# CLI-STORY-001: Load and display a starting grid in the CLI

**Priority**: Supporting
**Architecture references**: `docs/architecture/01-introduction-and-goals.md` §1.1 (F-1, F-3), §1.2; `docs/architecture/04-solution-strategy.md` §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.1, §5.3.2; `docs/architecture/06-runtime-view.md` §6.1, §6.5; `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/08-cross-cutting-concepts.md` §8.1, §8.3; `docs/architecture/10-quality-requirements.md` Q-3, Q-4; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-002, ADR-007, ADR-009; `docs/architecture/diagrams/c4-component-cli.puml`, `docs/architecture/diagrams/sequence-cli-load-and-next.puml`

AS A player I WANT to load and display a starting grid in the CLI SO THAT I can begin a Game of Life session from a saved plain-text grid.

## Scenarios

### SCENARIO 1: Load and display a valid grid in an interactive session

**Scenario ID**: CLI-STORY-001-S1

**GIVEN**
* the CLI is started as one interactive session with `python -m gameoflife.cli`
* a file named `blinker.txt` exists in `grids/` containing:
  ```text
  .....
  ..*..
  ..*..
  ..*..
  .....
  ```

**WHEN**
* the player enters `load blinker.txt`

**THEN**
* the CLI reads the named file from `grids/` through CLI Grid File I/O
* the Grid Text Codec parses the text into an in-memory grid
* the Terminal Presenter prints the grid as headerless rows of `*` and `.`, one line per row, identical to the grid text
* the CLI keeps the loaded grid as the current grid for the session
* the session continues at the prompt

## Sub-stories

### CLI-INFRA-001.1: Run the CLI interactive session in the Docker environment

**Architecture references**: `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-007, ADR-009; `Dockerfile`; `.github/workflows/ci.yml`

Docker packaging and the build/test baseline are provided by ENGINE-INFRA-001.1 and ENGINE-INFRA-002.1; this sub-story covers only CLI-specific runtime. The data store is the `grids/` folder of plain text files; event handling is not applicable because the architecture defines no events or queues.

#### Scenarios

##### SCENARIO 1: Start the CLI in the same Docker image

**Scenario ID**: CLI-INFRA-001.1-S1

**GIVEN**
* the `kata-tests` Docker image has been built as specified by ADR-007

**WHEN**
* a developer runs `docker run --rm -it kata-tests python -m gameoflife.cli`

**THEN**
* the CLI starts as one interactive session in the container
* the session presents a prompt and accepts commands including `load <name>`, `next`, `save <name>`, and `quit`

##### SCENARIO 2: CLI resolves grid files inside container grids folder

**Scenario ID**: CLI-INFRA-001.1-S2

**GIVEN**
* the container includes the `grids/` folder at `/app/grids` with sample grid files
* the CLI interactive session is started with `docker run --rm -it kata-tests python -m gameoflife.cli`

**WHEN**
* the player enters `load <name>` for a bare file name that exists in `grids/`

**THEN**
* the CLI resolves `<name>` inside `/app/grids` and reads the plain-text grid file

### CLI-BE-001.1: Handle CLI load command, session state, and engine coordination

**Architecture references**: `docs/architecture/04-solution-strategy.md` §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.1, §5.3.2; `docs/architecture/06-runtime-view.md` §6.1, §6.5; `docs/architecture/08-cross-cutting-concepts.md` §8.1, §8.3; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-002, ADR-009

The CLI Command Handler coordinates load requests, keeps the current grid for the session, uses CLI Grid File I/O for file access, and calls the shared Grid Text Codec for parsing/validation. It has no duplicated rules logic.

#### Scenarios

##### SCENARIO 1: Load a bare grid name into session state

**Scenario ID**: CLI-BE-001.1-S1

**GIVEN**
* the CLI interactive session has no current grid or has a previous current grid
* the player enters `load glider.txt` where `glider.txt` is a bare file name

**WHEN**
* the Command Handler processes the command

**THEN**
* the Command Handler treats `<name>` as a bare file name resolved inside `grids/`
* CLI Grid File I/O reads the named file
* the Grid Text Codec parses and validates the grid text
* the parsed grid becomes the current grid for the session

### CLI-FE-001.1: Present loaded grids in the terminal

**Architecture references**: `docs/architecture/05-building-block-view.md` §5.3.2; `docs/architecture/06-runtime-view.md` §6.1; `docs/architecture/08-cross-cutting-concepts.md` §8.2; `docs/architecture/09-architecture-decisions.md` ADR-002, ADR-009

The Terminal Presenter is the CLI user-facing presentation. It renders loaded grids without adding formatting not defined by the architecture.

#### Scenarios

##### SCENARIO 1: Render loaded grid as headerless text

**Scenario ID**: CLI-FE-001.1-S1

**GIVEN**
* the Command Handler has a successfully loaded current grid
* the grid text is:
  ```text
  .*.
  ..*
  ***
  ```

**WHEN**
* the Terminal Presenter displays the loaded grid

**THEN**
* it prints headerless rows of `*` and `.`, one line per row
* the output is identical to the grid text
* it prints no borders, dimensions, or generation labels
