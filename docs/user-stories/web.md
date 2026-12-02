# WEB-STORY-001: Load a named grid file in the Web UI

**Priority**: Supporting
**Architecture references**: `docs/architecture/01-introduction-and-goals.md` §1.1 (F-1, F-6), §1.2; `docs/architecture/04-solution-strategy.md` §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.1, §5.3.3, §5.3.4; `docs/architecture/06-runtime-view.md` §6.2.1, §6.5; `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/08-cross-cutting-concepts.md` §8.1, §8.2, §8.3; `docs/architecture/10-quality-requirements.md` Q-3, Q-4, Q-6; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-002, ADR-004, ADR-005, ADR-006, ADR-007, ADR-008; `docs/architecture/diagrams/c4-component-flask-backend.puml`, `docs/architecture/diagrams/sequence-webui-load.puml`

AS A player I WANT to load a named grid file in the Web UI SO THAT I can see a saved grid in the browser and use it as the current grid.

## Scenarios

### SCENARIO 1: Load a named grid file and show it on the page

**Scenario ID**: WEB-STORY-001-S1

**GIVEN**
* the Web UI is served by the Flask backend
* a file named `blinker.txt` exists in `grids/` containing:
  ```text
  .....
  ..*..
  ..*..
  ..*..
  .....
  ```

**WHEN**
* the browser sends `POST /load` with form field `name=blinker.txt`

**THEN**
* Flask Grid File I/O reads the named file from `grids/`
* the Engine Adapter and Grid Text Codec validate the grid text
* the response page shows the loaded grid text:
  ```text
  .....
  ..*..
  ..*..
  ..*..
  .....
  ```
* the page shows the current grid text so it can be used by later requests; the server keeps no grid state between requests

### SCENARIO 2: Show empty grid and forms on GET /

**Scenario ID**: WEB-STORY-001-S2

**GIVEN**
* the Web UI is served by the Flask backend

**WHEN**
* the browser sends `GET /`

**THEN**
* the response page shows an empty grid
* the response page shows the load, next and save forms
* the server keeps no grid state between requests

## Sub-stories

### WEB-INFRA-001.1: Run the Web UI in the Docker environment

**Architecture references**: `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/09-architecture-decisions.md` ADR-004, ADR-007, ADR-008; `Dockerfile`; `.github/workflows/ci.yml`

Docker packaging and the build/test baseline are provided by ENGINE-INFRA-001.1 and ENGINE-INFRA-002.1; this sub-story covers only Web UI-specific runtime. The data store is the `grids/` folder of plain text files; event handling is not applicable because the architecture defines no events or queues.

#### Scenarios

##### SCENARIO 1: Serve the Web UI on port 8000 in the container

**Scenario ID**: WEB-INFRA-001.1-S1

**GIVEN**
* the `kata-tests` Docker image has been built as specified by ADR-007

**WHEN**
* a developer runs `docker run -d --rm --name web-test -p 8000:8000 kata-tests`
* a developer runs `curl --fail http://localhost:8000/`

**THEN**
* the Flask backend starts on port 8000, listening on `0.0.0.0` inside the container, and serves the Web UI
* `GET /` returns a response page
* the developer can stop the container with `docker stop web-test`

### WEB-BE-001.1: Handle Web UI load requests

**Architecture references**: `docs/architecture/04-solution-strategy.md` §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.1, §5.3.3; `docs/architecture/06-runtime-view.md` §6.2.1, §6.5; `docs/architecture/08-cross-cutting-concepts.md` §8.1, §8.2, §8.3; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-002, ADR-004, ADR-005, ADR-006, ADR-008

The Flask HTTP Request Handler coordinates load requests and the initial page request. It validates file names before any file access, reads named files from `grids/` through Flask Grid File I/O, validates grid text through the shared Grid Text Codec, and returns rendered pages. The server keeps no grid state between requests.

#### Scenarios

##### SCENARIO 1: Load a valid named grid file

**Scenario ID**: WEB-BE-001.1-S1

**GIVEN**
* a valid grid file named `blinker.txt` exists in `grids/`

**WHEN**
* the HTTP Request Handler receives `POST /load` with form field `name=blinker.txt`

**THEN**
* the handler validates `name` against the ADR-006 rule `^[A-Za-z0-9_-]+\.txt$` before any file access
* Flask Grid File I/O reads `blinker.txt` from `grids/`
* the Engine Adapter uses the Grid Text Codec to validate the loaded grid text
* the Page Renderer returns a page containing the loaded grid text
* no server-side grid state is kept between requests

##### SCENARIO 2: Serve the initial page with empty grid and forms

**Scenario ID**: WEB-BE-001.1-S2

**GIVEN**
* the Flask backend is running

**WHEN**
* the HTTP Request Handler receives `GET /`

**THEN**
* the Page Renderer returns a page with an empty grid
* the page includes the load, next and save forms
* no server-side grid state is kept between requests

### WEB-FE-001.1: Display the loaded grid in the Web UI

**Architecture references**: `docs/architecture/05-building-block-view.md` §5.3.4; `docs/architecture/06-runtime-view.md` §6.2.1; `docs/architecture/08-cross-cutting-concepts.md` §8.2; `docs/architecture/09-architecture-decisions.md` ADR-005, ADR-008

The Web UI is a server-rendered page with no JavaScript. It displays the initial empty grid, the loaded grid text returned by Flask, and includes grid text in the page so the browser can send it in later requests.

#### Scenarios

##### SCENARIO 1: Show loaded grid text on the page

**Scenario ID**: WEB-FE-001.1-S1

**GIVEN**
* the Flask backend has returned a page for a successful `POST /load` of `blinker.txt`

**WHEN**
* the player views the response page

**THEN**
* the page shows the loaded grid text
* the page shows the grid text in a form field so the current grid can be sent in a later request
* the page is server-rendered with no JavaScript

##### SCENARIO 2: Show empty grid and forms on the initial page

**Scenario ID**: WEB-FE-001.1-S2

**GIVEN**
* the Flask backend has returned a page for `GET /`

**WHEN**
* the player views the response page

**THEN**
* the page shows an empty grid
* the page shows the load, next and save forms
* the page is server-rendered with no JavaScript

# WEB-STORY-002: Advance to the next generation in the Web UI

**Priority**: Supporting
**Architecture references**: `docs/architecture/01-introduction-and-goals.md` §1.1 (F-2, F-5), §1.2; `docs/architecture/04-solution-strategy.md` §4.1, §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.1, §5.3.3, §5.3.4; `docs/architecture/06-runtime-view.md` §6.2.2, §6.5; `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/08-cross-cutting-concepts.md` §8.1, §8.3; `docs/architecture/10-quality-requirements.md` Q-1, Q-2, Q-4, Q-5; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-003, ADR-004, ADR-005, ADR-007, ADR-008; `docs/architecture/diagrams/c4-component-flask-backend.puml`, `docs/architecture/diagrams/c4-component-engine.puml`, `docs/architecture/diagrams/sequence-webui-next.puml`

AS A player I WANT to advance to the next generation in the Web UI SO THAT I can see how my current grid evolves in the browser.

## Scenarios

### SCENARIO 1: Advance the current grid text to the next generation

**Scenario ID**: WEB-STORY-002-S1

**GIVEN**
* the Web UI page holds the current grid text:
  ```text
  .....
  ..*..
  ..*..
  ..*..
  .....
  ```

**WHEN**
* the browser sends `POST /next` with form field `grid` containing that grid text

**THEN**
* the Flask backend computes the next generation from the supplied grid text through the shared Game Engine
* no file name is sent and no file is read
* the response page shows the next-generation grid text:
  ```text
  .....
  .....
  .***.
  .....
  .....
  ```
* the page shows the next-generation grid text so it can be used by later requests; the server keeps no grid state between requests

## Open Points

- Q-2 performance verification has no specified reference hardware or measurement method (`docs/architecture/10-quality-requirements.md` §10.3).

## Sub-stories

### WEB-INFRA-002.1: Web UI next-generation runtime baseline

**Architecture references**: `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/09-architecture-decisions.md` ADR-007, ADR-008; `Dockerfile`; `.github/workflows/ci.yml`

No new WEB-specific infrastructure scenarios. Docker packaging and runtime baseline are provided by ENGINE-INFRA-001.1, ENGINE-INFRA-002.1, and WEB-INFRA-001.1. The data store is the `grids/` folder of plain text files; event handling is not applicable because the architecture defines no events or queues.

### WEB-BE-002.1: Handle Web UI next-generation requests

**Architecture references**: `docs/architecture/04-solution-strategy.md` §4.1, §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.1, §5.3.3; `docs/architecture/06-runtime-view.md` §6.2.2, §6.5; `docs/architecture/08-cross-cutting-concepts.md` §8.1, §8.3; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-003, ADR-005, ADR-008

The Flask HTTP Request Handler coordinates next-generation requests. The Engine Adapter passes the supplied grid text to the shared Grid Text Codec and Rules Engine and returns the next-generation grid text in a rendered page. No file is read or written.

#### Scenarios

##### SCENARIO 1: Compute next generation from supplied grid text

**Scenario ID**: WEB-BE-002.1-S1

**GIVEN**
* the HTTP Request Handler receives `POST /next` with form field `grid` containing valid grid text

**WHEN**
* the Engine Adapter processes the request

**THEN**
* the Grid Text Codec parses and validates the supplied grid text
* the Rules Engine computes the next generation from the parsed grid
* the Grid Text Codec formats the next generation as grid text
* the Page Renderer returns a page containing the next-generation grid text
* no file is read and no file is written

### WEB-FE-002.1: Display the next generation in the Web UI

**Architecture references**: `docs/architecture/05-building-block-view.md` §5.3.4; `docs/architecture/06-runtime-view.md` §6.2.2; `docs/architecture/08-cross-cutting-concepts.md` §8.2; `docs/architecture/09-architecture-decisions.md` ADR-005, ADR-008

The Web UI page displays the next-generation grid text returned by Flask and includes it in the page so the browser can send it in later requests.

#### Scenarios

##### SCENARIO 1: Show next-generation grid text on the page

**Scenario ID**: WEB-FE-002.1-S1

**GIVEN**
* the Flask backend has returned a page for a successful `POST /next`

**WHEN**
* the player views the response page

**THEN**
* the page shows the next-generation grid text
* the page shows the grid text in a form field so the current grid can be sent in a later request
* the page is server-rendered with no JavaScript

# WEB-STORY-003: Save the current generation from the Web UI

**Priority**: Supporting
**Architecture references**: `docs/architecture/01-introduction-and-goals.md` §1.1 (F-4), §1.2; `docs/architecture/04-solution-strategy.md` §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.1, §5.3.3, §5.3.4; `docs/architecture/06-runtime-view.md` §6.3.2, §6.5; `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/08-cross-cutting-concepts.md` §8.1, §8.3, §8.4; `docs/architecture/10-quality-requirements.md` Q-3; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-002, ADR-004, ADR-005, ADR-006, ADR-007, ADR-008; `docs/architecture/diagrams/c4-component-flask-backend.puml`, `docs/architecture/diagrams/sequence-webui-save.puml`

AS A player I WANT to save the current generation from the Web UI SO THAT I can reuse the grid later.

## Scenarios

### SCENARIO 1: Save the current grid text to a named file

**Scenario ID**: WEB-STORY-003-S1

**GIVEN**
* the Web UI page holds the current grid text:
  ```text
  .*.
  ..*
  ***
  ```

**WHEN**
* the browser sends `POST /save` with form fields `name=saved.txt` and `grid` containing that grid text

**THEN**
* Flask validates the supplied grid text through the shared Grid Text Codec
* Flask Grid File I/O writes the supplied grid text to `saved.txt` in `grids/`
* the response page shows a confirmation
* the server keeps no grid state between requests

### SCENARIO 2: Overwrite an existing file without asking

**Scenario ID**: WEB-STORY-003-S2

**GIVEN**
* the Web UI page holds valid grid text
* a file named `saved.txt` already exists in `grids/`

**WHEN**
* the browser sends `POST /save` with form fields `name=saved.txt` and `grid` containing the current grid text

**THEN**
* Flask Grid File I/O writes the supplied grid text to `saved.txt` in `grids/`
* the existing file is overwritten without asking
* the response page shows a confirmation
* the server keeps no grid state between requests

## Open Points

- Save confirmation wording is not specified (`docs/architecture/10-quality-requirements.md` §10.3; ADR-008 specifies a confirmation, not its wording).

## Sub-stories

### WEB-INFRA-003.1: Persist Web UI-saved grids through the container grids mount

**Architecture references**: `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/09-architecture-decisions.md` ADR-007, ADR-008; `Dockerfile`; `.github/workflows/ci.yml`

Docker packaging and the build/test baseline are provided by ENGINE-INFRA-001.1 and ENGINE-INFRA-002.1; Web UI runtime baseline is provided by WEB-INFRA-001.1. This sub-story covers only Web UI-specific save persistence verification. The data store is the `grids/` folder of plain text files; event handling is not applicable because the architecture defines no events or queues.

#### Scenarios

##### SCENARIO 1: Save a grid to a mounted grids folder through the Web UI

**Scenario ID**: WEB-INFRA-003.1-S1

**GIVEN**
* the `kata-tests` Docker image has been built as specified by ADR-007
* a host `grids/` directory is mounted to `/app/grids`

**WHEN**
* a developer runs `docker run -d --rm --name web-save-test --user "$(id -u):$(id -g)" -p 8000:8000 -v "$(pwd)/grids:/app/grids" kata-tests`
* a developer runs `curl --fail -X POST -d 'name=saved.txt' --data-urlencode $'grid=.*.\n..*\n***' http://localhost:8000/save`

**THEN**
* the save request returns a response page
* `grids/saved.txt` in the mounted host directory contains:
  ```text
  .*.
  ..*
  ***
  ```
* a developer can verify the content with `cat grids/saved.txt`
* the developer can stop the container with `docker stop web-save-test`

### WEB-BE-003.1: Handle Web UI save requests

**Architecture references**: `docs/architecture/04-solution-strategy.md` §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.1, §5.3.3; `docs/architecture/06-runtime-view.md` §6.3.2, §6.5; `docs/architecture/08-cross-cutting-concepts.md` §8.1, §8.3, §8.4; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-002, ADR-005, ADR-006, ADR-008

The Flask HTTP Request Handler coordinates save requests. It validates the file name before any file access, validates the supplied grid text through the shared Grid Text Codec, writes the grid text to `grids/`, and returns a confirmation page.

#### Scenarios

##### SCENARIO 1: Save valid grid text to a valid file name

**Scenario ID**: WEB-BE-003.1-S1

**GIVEN**
* the HTTP Request Handler receives `POST /save` with form fields `name=saved.txt` and `grid` containing valid grid text

**WHEN**
* the handler processes the request

**THEN**
* the handler validates `name` against the ADR-006 rule `^[A-Za-z0-9_-]+\.txt$` before any file access
* the Engine Adapter uses the Grid Text Codec to validate the supplied grid text
* Flask Grid File I/O writes the supplied grid text to `saved.txt` in `grids/`
* the Page Renderer returns a page with a confirmation
* no server-side grid state is kept between requests

##### SCENARIO 2: Overwrite an existing file without asking

**Scenario ID**: WEB-BE-003.1-S2

**GIVEN**
* the HTTP Request Handler receives `POST /save` with form fields `name=saved.txt` and `grid` containing valid grid text
* a file named `saved.txt` already exists in `grids/`

**WHEN**
* the handler processes the request

**THEN**
* the handler validates `name` against the ADR-006 rule `^[A-Za-z0-9_-]+\.txt$` before any file access
* Flask Grid File I/O writes the supplied grid text to `saved.txt` in `grids/`
* the existing file is overwritten without asking
* the Page Renderer returns a page with a confirmation
* no server-side grid state is kept between requests

### WEB-FE-003.1: Display save confirmation in the Web UI

**Architecture references**: `docs/architecture/05-building-block-view.md` §5.3.4; `docs/architecture/06-runtime-view.md` §6.3.2; `docs/architecture/08-cross-cutting-concepts.md` §8.2; `docs/architecture/09-architecture-decisions.md` ADR-005, ADR-008

The Web UI page displays the save confirmation returned by Flask.

#### Scenarios

##### SCENARIO 1: Show save confirmation on the page

**Scenario ID**: WEB-FE-003.1-S1

**GIVEN**
* the Flask backend has returned a page for a successful `POST /save`

**WHEN**
* the player views the response page

**THEN**
* the page shows a confirmation
* the page is server-rendered with no JavaScript
* exact confirmation wording is not specified

# WEB-STORY-004: Show clear errors in the Web UI: invalid grid, missing file

**Priority**: Supporting
**Architecture references**: `docs/architecture/01-introduction-and-goals.md` §1.1 (F-1, F-6), §1.2; `docs/architecture/04-solution-strategy.md` §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.1, §5.3.3, §5.3.4; `docs/architecture/06-runtime-view.md` §6.2.1, §6.2.2, §6.3.2, §6.4, §6.5; `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/08-cross-cutting-concepts.md` §8.1, §8.2, §8.3; `docs/architecture/10-quality-requirements.md` Q-3, Q-6; `docs/architecture/11-risks-and-technical-debts.md` R-4; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-002, ADR-004, ADR-005, ADR-008; `docs/architecture/diagrams/c4-component-flask-backend.puml`, `docs/architecture/diagrams/sequence-webui-load.puml`, `docs/architecture/diagrams/sequence-invalid-file.puml`

AS A player I WANT clear error messages when Web UI grid input or file operations fail SO THAT I understand what went wrong and the invalid data is not processed.

## Scenarios

### SCENARIO 1: Show a clear error when loading an invalid grid file

**Scenario ID**: WEB-STORY-004-S1

**GIVEN**
* the Web UI is served by the Flask backend
* a file named `bad.txt` exists in `grids/` containing invalid grid text:
  ```text
  .*.
  .X*
  ***
  ```

**WHEN**
* the browser sends `POST /load` with form field `name=bad.txt`

**THEN**
* the Grid Text Codec detects the format violation
* the invalid grid is not processed as a valid current grid
* the response page shows an error message
* the server keeps no grid state between requests

### SCENARIO 2: Show a clear error when loading a missing file

**Scenario ID**: WEB-STORY-004-S2

**GIVEN**
* the Web UI is served by the Flask backend
* no file named `missing.txt` exists in `grids/`

**WHEN**
* the browser sends `POST /load` with form field `name=missing.txt`

**THEN**
* the Flask backend cannot read the named file from `grids/`
* no grid is loaded as the current grid
* the response page shows an error message
* the server keeps no grid state between requests

### SCENARIO 3: Show a clear error for invalid grid text on next

**Scenario ID**: WEB-STORY-004-S3

**GIVEN**
* the Web UI is served by the Flask backend

**WHEN**
* the browser sends `POST /next` with form field `grid` containing invalid grid text with a disallowed character:
  ```text
  .*.
  .X*
  ***
  ```

**THEN**
* the Grid Text Codec detects the format violation
* no next generation is computed
* the response page shows an error message
* the server keeps no grid state between requests

### SCENARIO 4: Show a clear error for invalid grid text on save

**Scenario ID**: WEB-STORY-004-S4

**GIVEN**
* the Web UI is served by the Flask backend

**WHEN**
* the browser sends `POST /save` with form fields `name=saved.txt` and `grid` containing invalid grid text with a disallowed character:
  ```text
  .*.
  .X*
  ***
  ```

**THEN**
* the Grid Text Codec detects the format violation
* no file is written
* the response page shows an error message
* the server keeps no grid state between requests

## Open Points

- "Clear error message" wording is not specified (`docs/architecture/10-quality-requirements.md` §10.3; ADR-008).
- ADR-002 format edge cases such as empty grid files are not fully specified (`docs/architecture/11-risks-and-technical-debts.md` R-4); this story does not define behavior for unspecified format edge cases.

## Sub-stories

### WEB-INFRA-004.1: Web UI error-handling runtime baseline

**Architecture references**: `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/09-architecture-decisions.md` ADR-007, ADR-008; `Dockerfile`; `.github/workflows/ci.yml`

No new WEB-specific infrastructure scenarios. Docker packaging and runtime baseline are provided by ENGINE-INFRA-001.1, ENGINE-INFRA-002.1, and WEB-INFRA-001.1. The data store is the `grids/` folder of plain text files; event handling is not applicable because the architecture defines no events or queues.

### WEB-BE-004.1: Handle Web UI invalid grid and missing file errors

**Architecture references**: `docs/architecture/04-solution-strategy.md` §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.1, §5.3.3; `docs/architecture/06-runtime-view.md` §6.2.1, §6.2.2, §6.3.2, §6.4, §6.5; `docs/architecture/08-cross-cutting-concepts.md` §8.1, §8.2, §8.3; `docs/architecture/10-quality-requirements.md` Q-6; `docs/architecture/09-architecture-decisions.md` ADR-001, ADR-002, ADR-005, ADR-008

The Flask HTTP Request Handler coordinates Web UI error handling for invalid grid text and missing files. It uses the shared Grid Text Codec for validation and returns error pages without processing invalid data.

#### Scenarios

##### SCENARIO 1: Return an error page for an invalid loaded grid file

**Scenario ID**: WEB-BE-004.1-S1

**GIVEN**
* the HTTP Request Handler receives `POST /load` with form field `name=bad.txt`
* `bad.txt` exists in `grids/` but contains invalid grid text

**WHEN**
* Flask Grid File I/O reads the file and the Engine Adapter passes the text to the Grid Text Codec

**THEN**
* the Grid Text Codec reports an invalid-grid error
* the handler does not process the invalid grid as a valid current grid
* the Page Renderer returns a page showing an error message
* no server-side grid state is kept between requests

##### SCENARIO 2: Return an error page for a missing grid file

**Scenario ID**: WEB-BE-004.1-S2

**GIVEN**
* the HTTP Request Handler receives `POST /load` with form field `name=missing.txt`
* no file named `missing.txt` exists in `grids/`

**WHEN**
* Flask Grid File I/O attempts to read the named file

**THEN**
* the handler treats the load as failed
* no grid is loaded as the current grid
* the Page Renderer returns a page showing an error message
* no server-side grid state is kept between requests

##### SCENARIO 3: Return an error page for invalid grid text on next

**Scenario ID**: WEB-BE-004.1-S3

**GIVEN**
* the HTTP Request Handler receives `POST /next` with form field `grid` containing invalid grid text with a disallowed character

**WHEN**
* the Engine Adapter passes the text to the Grid Text Codec

**THEN**
* the Grid Text Codec reports an invalid-grid error
* the handler does not compute a next generation
* the Page Renderer returns a page showing an error message
* no server-side grid state is kept between requests

##### SCENARIO 4: Return an error page for invalid grid text on save

**Scenario ID**: WEB-BE-004.1-S4

**GIVEN**
* the HTTP Request Handler receives `POST /save` with form fields `name=saved.txt` and `grid` containing invalid grid text with a disallowed character

**WHEN**
* the handler validates the supplied grid text through the Grid Text Codec

**THEN**
* the Grid Text Codec reports an invalid-grid error
* the handler does not write a file
* the Page Renderer returns a page showing an error message
* no server-side grid state is kept between requests

### WEB-FE-004.1: Display Web UI errors

**Architecture references**: `docs/architecture/05-building-block-view.md` §5.3.4; `docs/architecture/06-runtime-view.md` §6.4; `docs/architecture/08-cross-cutting-concepts.md` §8.2; `docs/architecture/10-quality-requirements.md` Q-6; `docs/architecture/09-architecture-decisions.md` ADR-008

The Web UI page displays invalid-grid and missing-file errors returned by Flask.

#### Scenarios

##### SCENARIO 1: Show error message for invalid grid file load

**Scenario ID**: WEB-FE-004.1-S1

**GIVEN**
* the Flask backend has returned a page for an invalid `POST /load` request where the file contains invalid grid text

**WHEN**
* the player views the response page

**THEN**
* the page shows an error message
* the page does not show an invalid grid as a successfully loaded current grid
* the page is server-rendered with no JavaScript
* exact error wording is not specified

##### SCENARIO 2: Show error message for missing grid file load

**Scenario ID**: WEB-FE-004.1-S2

**GIVEN**
* the Flask backend has returned a page for a `POST /load` request where the named file does not exist

**WHEN**
* the player views the response page

**THEN**
* the page shows an error message
* the page does not show a successfully loaded current grid
* the page is server-rendered with no JavaScript
* exact error wording is not specified

##### SCENARIO 3: Show error message for invalid grid text on next

**Scenario ID**: WEB-FE-004.1-S3

**GIVEN**
* the Flask backend has returned a page for a `POST /next` request containing invalid grid text

**WHEN**
* the player views the response page

**THEN**
* the page shows an error message
* the page does not show a next-generation grid as a successful result
* the page is server-rendered with no JavaScript
* exact error wording is not specified

##### SCENARIO 4: Show error message for invalid grid text on save

**Scenario ID**: WEB-FE-004.1-S4

**GIVEN**
* the Flask backend has returned a page for a `POST /save` request containing invalid grid text

**WHEN**
* the player views the response page

**THEN**
* the page shows an error message
* the page does not show a successful save confirmation
* the page is server-rendered with no JavaScript
* exact error wording is not specified

# WEB-STORY-005: Reject invalid Web UI file names with a clear error

**Priority**: Supporting
**Architecture references**: `docs/architecture/01-introduction-and-goals.md` §1.1 (F-6), §1.2; `docs/architecture/04-solution-strategy.md` §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.3, §5.3.4; `docs/architecture/06-runtime-view.md` §6.5; `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/08-cross-cutting-concepts.md` §8.2, §8.4; `docs/architecture/10-quality-requirements.md` Q-6; `docs/architecture/11-risks-and-technical-debts.md` R-9, TD-1; `docs/architecture/09-architecture-decisions.md` ADR-005, ADR-006, ADR-007, ADR-008; `docs/architecture/diagrams/c4-component-flask-backend.puml`

AS A player I WANT invalid Web UI file names to be rejected with a clear error SO THAT file access stays within the expected `grids/` location and I get predictable feedback.

## Scenarios

### SCENARIO 1: Reject an invalid file name on load

**Scenario ID**: WEB-STORY-005-S1

**GIVEN**
* the Web UI is served by the Flask backend

**WHEN**
* the browser sends `POST /load` with form field `name=../secret.txt`

**THEN**
* the Flask backend rejects the name because it does not match `^[A-Za-z0-9_-]+\.txt$`
* the name is rejected before any file access
* the response page shows an error message

### SCENARIO 2: Reject an invalid file name on save

**Scenario ID**: WEB-STORY-005-S2

**GIVEN**
* the Web UI page holds valid grid text:
  ```text
  .*.
  ..*
  ***
  ```

**WHEN**
* the browser sends `POST /save` with form fields `name=../secret.txt` and `grid` containing that grid text

**THEN**
* the Flask backend rejects the name because it does not match `^[A-Za-z0-9_-]+\.txt$`
* the name is rejected before any file access
* the response page shows an error message

## Open Points

- "Clear error message" wording is not specified (`docs/architecture/10-quality-requirements.md` §10.3; ADR-006/ADR-008).

## Sub-stories

### WEB-INFRA-005.1: Web UI file-name validation runtime baseline

**Architecture references**: `docs/architecture/07-deployment-view.md` §7.1, §7.2; `docs/architecture/09-architecture-decisions.md` ADR-006, ADR-007, ADR-008; `Dockerfile`; `.github/workflows/ci.yml`

No new WEB-specific infrastructure scenarios. Docker packaging and runtime baseline are provided by ENGINE-INFRA-001.1, ENGINE-INFRA-002.1, and WEB-INFRA-001.1. The data store is the `grids/` folder of plain text files; event handling is not applicable because the architecture defines no events or queues.

### WEB-BE-005.1: Validate Web UI file names before file access

**Architecture references**: `docs/architecture/04-solution-strategy.md` §4.2, §4.3; `docs/architecture/05-building-block-view.md` §5.2, §5.3.3; `docs/architecture/06-runtime-view.md` §6.5; `docs/architecture/08-cross-cutting-concepts.md` §8.2, §8.4; `docs/architecture/10-quality-requirements.md` Q-6; `docs/architecture/11-risks-and-technical-debts.md` R-9, TD-1; `docs/architecture/09-architecture-decisions.md` ADR-005, ADR-006, ADR-008

The Flask HTTP Request Handler validates Web UI file names before load or save file access. It applies the ADR-006 rule and does not use the ADR-009 CLI name rule.

#### Scenarios

##### SCENARIO 1: Reject invalid names before load or save file access

**Scenario ID**: WEB-BE-005.1-S1

**GIVEN**
* the HTTP Request Handler receives `POST /load` or `POST /save` with a `name` form field

**WHEN**
* the handler validates names `grid 1.txt`, `a.b.txt`, and `grid`

**THEN**
* the handler rejects each of those names because they do not match `^[A-Za-z0-9_-]+\.txt$`
* the handler rejects each invalid name before any file access
* the handler does not read from or write to `grids/` for those requests
* the Page Renderer returns a page showing an error message

**WHEN**
* the handler validates the name `grid-1.txt`

**THEN**
* the handler accepts `grid-1.txt` because it matches `^[A-Za-z0-9_-]+\.txt$`
* the handler may continue with the requested load or save file access for that valid name

### WEB-FE-005.1: Display invalid file-name errors in the Web UI

**Architecture references**: `docs/architecture/05-building-block-view.md` §5.3.4; `docs/architecture/08-cross-cutting-concepts.md` §8.2; `docs/architecture/10-quality-requirements.md` Q-6; `docs/architecture/09-architecture-decisions.md` ADR-006, ADR-008

The Web UI page displays invalid file-name errors returned by Flask.

#### Scenarios

##### SCENARIO 1: Show error message for invalid file name

**Scenario ID**: WEB-FE-005.1-S1

**GIVEN**
* the Flask backend has returned a page for a load or save request with an invalid `name`

**WHEN**
* the player views the response page

**THEN**
* the page shows an error message
* the page does not show a successful load or save result for that request
* the page is server-rendered with no JavaScript
* exact error wording is not specified
