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

### SCENARIO 2: Leave the session

**Scenario ID**: CLI-STORY-001-S2

**GIVEN**
* the CLI interactive session is running

**WHEN**
* the player enters `quit`, or the CLI receives end of input (Ctrl+D or a closed pipe)

**THEN**
* the CLI ends the session
* the process exits with code 0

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

##### SCENARIO 2: End session on quit or end of input

**Scenario ID**: CLI-BE-001.1-S2

**GIVEN**
* the CLI interactive session is running

**WHEN**
* the Command Handler receives `quit`, or receives end of input (Ctrl+D or a closed pipe)

**THEN**
* the Command Handler ends the interactive session
* the CLI process exits with code 0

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

# CLI-STORY-002: Advance to the next generation in the CLI

**Priority**: Supporting
**Architecture references**: `docs/architecture/01-introduction-and-goals.md` §1.1 (F-2, F-3, F-5), §1.2; `docs/architecture/04-solution-strategy.md` §4.1, §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.1, §5.3.2; `docs/architecture/06-runtime-view.md` §6.1, §6.5; `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/08-cross-cutting-concepts.md` §8.1, §8.3; `docs/architecture/10-quality-requirements.md` Q-1, Q-2, Q-4, Q-5; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-003, ADR-007, ADR-009; `docs/architecture/diagrams/c4-component-cli.puml`, `docs/architecture/diagrams/c4-component-engine.puml`, `docs/architecture/diagrams/sequence-cli-load-and-next.puml`

AS A player I WANT to advance to the next generation in the CLI SO THAT I can see how my loaded grid evolves.

## Scenarios

### SCENARIO 1: Advance a loaded grid to the next generation

**Scenario ID**: CLI-STORY-002-S1

**GIVEN**
* the CLI interactive session is running
* the current grid is the loaded 5x5 blinker:
  ```text
  .....
  ..*..
  ..*..
  ..*..
  .....
  ```

**WHEN**
* the player enters `next`

**THEN**
* the Command Handler calls the shared Game Engine Rules Engine with the current in-memory grid
* the Rules Engine computes the next generation using Conway's rules
* the Terminal Presenter prints the next generation as headerless rows of `*` and `.`, one line per row, identical to the grid text:
  ```text
  .....
  .....
  .***.
  .....
  .....
  ```
* the CLI keeps the next generation as the current grid for the session
* no file is written
* the session continues at the prompt

## Open Points

- Q-2 performance verification has no specified reference hardware or measurement method (`docs/architecture/10-quality-requirements.md` §10.3).

## Sub-stories

### CLI-INFRA-002.1: Run the CLI next command in the Docker environment

**Architecture references**: `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/09-architecture-decisions.md` ADR-007, ADR-009; `Dockerfile`; `.github/workflows/ci.yml`

Docker packaging and the build/test baseline are provided by ENGINE-INFRA-001.1 and ENGINE-INFRA-002.1; CLI interactive runtime baseline is provided by CLI-INFRA-001.1. This sub-story covers only CLI-specific next-generation runtime verification. The data store is the `grids/` folder of plain text files; event handling is not applicable because the architecture defines no events or queues.

#### Scenarios

##### SCENARIO 1: Advance a loaded grid in the containerized CLI session

**Scenario ID**: CLI-INFRA-002.1-S1

**GIVEN**
* the `kata-tests` Docker image has been built as specified by ADR-007
* the container includes the `grids/` folder at `/app/grids` with sample grid files

**WHEN**
* a developer runs `printf 'load blinker.txt\nnext\nquit\n' | docker run --rm -i kata-tests python -m gameoflife.cli`

**THEN**
* the CLI session loads `blinker.txt`, computes the next generation, and prints the resulting grid
* the command exits successfully after `quit`

### CLI-BE-002.1: Handle CLI next command and session grid evolution

**Architecture references**: `docs/architecture/04-solution-strategy.md` §4.1, §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.1, §5.3.2; `docs/architecture/06-runtime-view.md` §6.1, §6.5; `docs/architecture/08-cross-cutting-concepts.md` §8.1, §8.3; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-003, ADR-009

The CLI Command Handler coordinates the `next` command using the current session grid and calls the shared Game Engine. It performs no file I/O and duplicates no rules logic.

#### Scenarios

##### SCENARIO 1: Compute next generation from current session grid

**Scenario ID**: CLI-BE-002.1-S1

**GIVEN**
* the CLI interactive session has a current in-memory grid

**WHEN**
* the Command Handler processes `next`

**THEN**
* the Command Handler passes the current grid to the shared Game Engine Rules Engine
* the Rules Engine returns the next generation
* the returned grid becomes the current grid for the session
* no file read or write occurs

### CLI-FE-002.1: Present the next generation in the terminal

**Architecture references**: `docs/architecture/05-building-block-view.md` §5.3.2; `docs/architecture/06-runtime-view.md` §6.1; `docs/architecture/08-cross-cutting-concepts.md` §8.2; `docs/architecture/09-architecture-decisions.md` ADR-002, ADR-009

The Terminal Presenter renders the next generation without adding formatting not defined by the architecture.

#### Scenarios

##### SCENARIO 1: Render next generation as headerless text

**Scenario ID**: CLI-FE-002.1-S1

**GIVEN**
* the Command Handler has produced the next generation for the current grid
* the next generation grid text is:
  ```text
  .....
  .....
  .***.
  .....
  .....
  ```

**WHEN**
* the Terminal Presenter displays the next generation

**THEN**
* it prints headerless rows of `*` and `.`, one line per row
* the output is identical to the grid text
* it prints no borders, dimensions, or generation labels

# CLI-STORY-003: Save the current generation from the CLI

**Priority**: Supporting
**Architecture references**: `docs/architecture/01-introduction-and-goals.md` §1.1 (F-3, F-4), §1.2; `docs/architecture/04-solution-strategy.md` §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.1, §5.3.2; `docs/architecture/06-runtime-view.md` §6.3.1, §6.5; `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/08-cross-cutting-concepts.md` §8.1, §8.3, §8.4; `docs/architecture/10-quality-requirements.md` Q-3; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-002, ADR-007, ADR-009; `docs/architecture/diagrams/c4-component-cli.puml`, `docs/architecture/diagrams/c4-component-engine.puml`, `docs/architecture/diagrams/sequence-save-generation.puml`

AS A player I WANT to save the current generation from the CLI SO THAT I can reuse the grid later.

## Scenarios

### SCENARIO 1: Save the current grid to a named file

**Scenario ID**: CLI-STORY-003-S1

**GIVEN**
* the CLI interactive session is running
* the current grid is:
  ```text
  .*.
  ..*
  ***
  ```
* the player provides the bare file name `saved.txt`

**WHEN**
* the player enters `save saved.txt`

**THEN**
* CLI Grid File I/O asks the Grid Text Codec to format the current in-memory grid as headerless `*` and `.` text
* CLI Grid File I/O writes the formatted text to `saved.txt` in `grids/`
* the Terminal Presenter reports the save result to the player
* the session continues at the prompt

### SCENARIO 2: Overwrite an existing file without asking

**Scenario ID**: CLI-STORY-003-S2

**GIVEN**
* the CLI interactive session is running
* the current grid is loaded
* a file named `saved.txt` already exists in `grids/`

**WHEN**
* the player enters `save saved.txt`

**THEN**
* CLI Grid File I/O writes the formatted current grid text to `saved.txt` in `grids/`
* the existing file is overwritten without asking
* the Terminal Presenter reports the save result to the player
* the session continues at the prompt

## Open Points

- "Clear error message" / save confirmation wording is not specified (`docs/architecture/10-quality-requirements.md` §10.3; ADR-009).

## Sub-stories

### CLI-INFRA-003.1: Persist CLI-saved grids through the container grids mount

**Architecture references**: `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/09-architecture-decisions.md` ADR-007, ADR-009; `Dockerfile`; `.github/workflows/ci.yml`

Docker packaging and the build/test baseline are provided by ENGINE-INFRA-001.1 and ENGINE-INFRA-002.1; CLI interactive runtime baseline is provided by CLI-INFRA-001.1. This sub-story covers only CLI-specific save persistence verification. The data store is the `grids/` folder of plain text files; event handling is not applicable because the architecture defines no events or queues.

#### Scenarios

##### SCENARIO 1: Save a grid to a mounted grids folder

**Scenario ID**: CLI-INFRA-003.1-S1

**GIVEN**
* the `kata-tests` Docker image has been built as specified by ADR-007
* a host `grids/` directory is mounted to `/app/grids`
* the host `grids/` directory contains `blinker.txt` because a mount replaces the image's folder

**WHEN**
* a developer runs `printf 'load blinker.txt\nsave saved.txt\nquit\n' | docker run --rm -i --user "$(id -u):$(id -g)" -v "$(pwd)/grids:/app/grids" kata-tests python -m gameoflife.cli`

**THEN**
* the CLI session writes `saved.txt` inside `/app/grids`
* the saved file remains available in the mounted host `grids/` directory after the container exits

### CLI-BE-003.1: Handle CLI save command and file writing

**Architecture references**: `docs/architecture/04-solution-strategy.md` §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.1, §5.3.2; `docs/architecture/06-runtime-view.md` §6.3.1, §6.5; `docs/architecture/08-cross-cutting-concepts.md` §8.1, §8.3, §8.4; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-002, ADR-009

The CLI Command Handler coordinates save requests using the current session grid. CLI Grid File I/O formats the grid through the shared Grid Text Codec and writes it to `grids/`.

#### Scenarios

##### SCENARIO 1: Save current session grid to grids folder

**Scenario ID**: CLI-BE-003.1-S1

**GIVEN**
* the CLI interactive session has a current in-memory grid
* the player enters `save saved.txt` where `saved.txt` is a bare file name

**WHEN**
* the Command Handler processes the command

**THEN**
* the Command Handler treats `<name>` as a bare file name resolved inside `grids/`
* CLI Grid File I/O requests formatted headerless `*` and `.` text from the Grid Text Codec
* CLI Grid File I/O writes the formatted text to the named file in `grids/`
* the current grid remains available in the session after saving

##### SCENARIO 2: Overwrite existing file without asking

**Scenario ID**: CLI-BE-003.1-S2

**GIVEN**
* the CLI interactive session has a current in-memory grid
* the target bare file name already exists in `grids/`

**WHEN**
* the Command Handler processes `save <name>`

**THEN**
* CLI Grid File I/O writes the formatted grid text to the named file
* the existing file is overwritten without asking
* the current grid remains available in the session after saving

### CLI-FE-003.1: Present save confirmation in the terminal

**Architecture references**: `docs/architecture/05-building-block-view.md` §5.3.2; `docs/architecture/06-runtime-view.md` §6.3.1; `docs/architecture/08-cross-cutting-concepts.md` §8.2; `docs/architecture/09-architecture-decisions.md` ADR-009

The Terminal Presenter reports the save result to the player without adding formatting not defined by the architecture.

#### Scenarios

##### SCENARIO 1: Render save result and continue session

**Scenario ID**: CLI-FE-003.1-S1

**GIVEN**
* the Command Handler has successfully saved the current grid to `grids/saved.txt`

**WHEN**
* the Terminal Presenter reports the result

**THEN**
* it shows a clear save confirmation or result message to the player
* the interactive session continues at the prompt
* exact wording is not specified

# CLI-STORY-004: Show clear errors in the CLI

**Priority**: Supporting
**Architecture references**: `docs/architecture/01-introduction-and-goals.md` §1.1 (F-1, F-6), §1.2; `docs/architecture/04-solution-strategy.md` §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.1, §5.3.2; `docs/architecture/06-runtime-view.md` §6.1, §6.4, §6.5; `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/08-cross-cutting-concepts.md` §8.1, §8.2, §8.3; `docs/architecture/10-quality-requirements.md` Q-3, Q-6; `docs/architecture/11-risks-and-technical-debts.md` R-4; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-002, ADR-006, ADR-007, ADR-009; `docs/architecture/diagrams/c4-component-cli.puml`, `docs/architecture/diagrams/sequence-invalid-file.puml`

AS A player I WANT clear error messages when CLI input or file operations fail SO THAT I can understand what went wrong and continue the session.

## Scenarios

### SCENARIO 1: Reject a file name containing a path separator

**Scenario ID**: CLI-STORY-004-S1

**GIVEN**
* the CLI interactive session is running

**WHEN**
* the player enters `load ../secret.txt` or any `load <name>` / `save <name>` command where `<name>` contains `/` or `\`

**THEN**
* the CLI rejects the name before inappropriate file access
* the Terminal Presenter shows a clear error message
* the session continues; exact wording is not specified

### SCENARIO 2: Show a clear error for a missing or unreadable grid file

**Scenario ID**: CLI-STORY-004-S2

**GIVEN**
* the CLI interactive session is running
* the player enters `load missing.txt` and the named file does not exist or cannot be read from `grids/`

**WHEN**
* CLI Grid File I/O attempts to read the file

**THEN**
* no grid is loaded as the current grid
* the Terminal Presenter shows a clear error message
* the session continues; exact wording is not specified

### SCENARIO 3: Show a clear error for an invalid grid file

**Scenario ID**: CLI-STORY-004-S3

**GIVEN**
* the CLI interactive session is running
* a file in `grids/` contains invalid grid text that the Grid Text Codec rejects

**WHEN**
* the player enters `load <name>` for that file

**THEN**
* the Grid Text Codec reports an invalid-grid error
* no invalid grid is processed as a valid current grid
* the Terminal Presenter shows a clear error message
* the session continues; exact wording is not specified

### SCENARIO 4: Show a clear error for unknown or incomplete commands

**Scenario ID**: CLI-STORY-004-S4

**GIVEN**
* the CLI interactive session is running

**WHEN**
* the player enters an unknown command or an incomplete command

**THEN**
* the Command Handler rejects the command
* the Terminal Presenter shows a clear error message
* the session continues; exact wording is not specified

### SCENARIO 5: Show a clear error when next or save has no current grid

**Scenario ID**: CLI-STORY-004-S5

**GIVEN**
* the CLI interactive session is running
* no current grid is loaded

**WHEN**
* the player enters `next` or `save <name>`

**THEN**
* the Command Handler rejects the command
* the Terminal Presenter shows a clear error message
* no generation is computed and no file is written
* the session continues; exact wording is not specified

## Open Points

- "Clear error message" wording is not specified (`docs/architecture/10-quality-requirements.md` §10.3; ADR-009).
- ADR-002 format edge cases such as empty grid files are not fully specified (`docs/architecture/11-risks-and-technical-debts.md` R-4); this story does not define behavior for unspecified format edge cases.

## Sub-stories

### CLI-INFRA-004.1: CLI error-handling runtime baseline

**Architecture references**: `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/09-architecture-decisions.md` ADR-007, ADR-009; `Dockerfile`; `.github/workflows/ci.yml`

No new CLI-specific infrastructure scenarios. Docker packaging and runtime baseline are provided by ENGINE-INFRA-001.1, ENGINE-INFRA-002.1, and CLI-INFRA-001.1. The data store is the `grids/` folder of plain text files; event handling is not applicable because the architecture defines no events or queues.

### CLI-BE-004.1: Validate CLI commands and handle failures without terminating the session

**Architecture references**: `docs/architecture/04-solution-strategy.md` §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.1, §5.3.2; `docs/architecture/06-runtime-view.md` §6.1, §6.4, §6.5; `docs/architecture/08-cross-cutting-concepts.md` §8.1, §8.2, §8.3; `docs/architecture/10-quality-requirements.md` Q-6; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-002, ADR-006, ADR-009

The CLI Command Handler validates commands and file names, coordinates error reporting, and keeps the session usable after failures. It applies the ADR-009 CLI file-name rule and does not apply the ADR-006 Web UI name rule.

#### Scenarios

##### SCENARIO 1: Reject invalid CLI file names and command misuse

**Scenario ID**: CLI-BE-004.1-S1

**GIVEN**
* the CLI interactive session is running

**WHEN**
* the player enters a load/save name containing `/` or `\`, an unknown or incomplete command, or `next`/`save <name>` with no current grid loaded

**THEN**
* the Command Handler rejects the input
* it does not perform inappropriate file access, generation, or save processing
* it reports a clear error to the Terminal Presenter
* the session remains active

##### SCENARIO 2: Handle missing, unreadable, or invalid grid files

**Scenario ID**: CLI-BE-004.1-S2

**GIVEN**
* the CLI interactive session is running
* a load command targets a missing/unreadable file or a file containing invalid grid text

**WHEN**
* CLI Grid File I/O or the Grid Text Codec reports a failure

**THEN**
* the Command Handler treats the load as failed
* no invalid grid becomes the current grid
* it reports a clear error to the Terminal Presenter
* the session remains active

### CLI-FE-004.1: Present CLI errors and continue the session

**Architecture references**: `docs/architecture/05-building-block-view.md` §5.3.2; `docs/architecture/06-runtime-view.md` §6.4; `docs/architecture/08-cross-cutting-concepts.md` §8.2; `docs/architecture/10-quality-requirements.md` Q-6; `docs/architecture/09-architecture-decisions.md` ADR-009

The Terminal Presenter reports CLI failures clearly without terminating the session.

#### Scenarios

##### SCENARIO 1: Render clear error and keep prompt available

**Scenario ID**: CLI-FE-004.1-S1

**GIVEN**
* the Command Handler has reported a rejected name, missing/unreadable file, invalid grid text, unknown/incomplete command, or next/save-with-no-grid-loaded failure

**WHEN**
* the Terminal Presenter displays the failure

**THEN**
* it shows a clear error message to the player
* it does not render an invalid grid or a successful save/advance result
* the interactive session continues at the prompt
* exact wording is not specified
