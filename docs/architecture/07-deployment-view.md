# 7. Deployment View

This chapter maps the containers from Chapter 5 onto runtime locations. The available
material prescribes neither an operating system, a hosting platform nor network
details beyond what ADR-007 specifies for the Docker image, so this view stays minimal
and marks remaining items as open rather than choosing them.

## 7.1 Deployment Diagram

![Deployment diagram for Game of Life Simulator](diagrams/c4-deployment.svg)

Source: [`c4-deployment.puml`](diagrams/c4-deployment.puml).

| Node | Deployed elements | Role |
| --- | --- | --- |
| Player machine (web browser) | Web UI page | Holds the current grid text in the browser, displays it and sends load, next and save interactions to the Flask backend over HTTP. |
| Simulator host (Python 3.12 runtime; OS not specified) | CLI, Flask backend, Game Engine core library instances, grid text files in `grids/` | Runs both interfaces and stores the grids in a `grids/` folder on the local file system. |

Notes on the mapping:

- The **Game Engine core library** is loaded in-process by the CLI and by the Flask
  backend; it is not a separately deployed service. The diagram therefore shows one
  library instance per calling process.
- The **grid text files** live in a `grids/` folder inside the container at
  `/app/grids`, and the image contains the sample grids. The CLI reads and writes
  them, while Flask reads a named file on load and writes one on save. The
  next-generation path uses grid text from the page and does not touch this folder
  (ADR-005). They are files, not a database; no database node appears in the
  diagram.
- The **Web UI page** is served by the Flask backend to a browser on the player
  machine and holds the current grid text between requests. The only inter-node
  connection is HTTP between the page and the backend.

## 7.2 Runtime Requirements

| Element | Requirement | Source |
| --- | --- | --- |
| Docker image | One Docker image, built with `docker build -t kata-tests .`. Docker is the packaging and run environment; it does not change the architecture of the application. | ADR-007 |
| Simulator host / container runtime | Python 3.12 runtime available to run the CLI and the Flask backend. | Chapter 2, T-1; ADR-001; ADR-007 |
| Flask backend | Flask available in the Python environment. The default container command `docker run -p 8000:8000 kata-tests` starts the Flask backend on port 8000, listening on `0.0.0.0` inside the container, and serves the Web UI. | Chapter 1 decision 3; Chapter 2, T-5; ADR-004; ADR-007 |
| Grid files | A `grids/` folder inside the container at `/app/grids`, containing the sample grids, with read access for loading named grids and write access for saving named generations. Grids saved by the Web UI or CLI persist only if the folder is mounted, for example: `docker run -p 8000:8000 -v "$(pwd)/grids:/app/grids" kata-tests`. | F-1, F-4; ADR-001; ADR-005; ADR-007 |
| Player machine | A web browser able to display the served page and send HTTP requests. | Chapter 5 Web UI container |
| Tests | Tests run in the same image: `docker run --rm kata-tests pytest tests/`. | ADR-007 |
| CLI | The CLI runs in the same image, for example: `docker run --rm -it kata-tests python -m gameoflife.cli`. | ADR-007 |
| External services | None required; there is no database and no separate engine service. | ADR-001; Chapter 4 |

## 7.3 Deployment Notes and Open Points

- The Docker image defined by ADR-007 provides the packaging and run environment for
  the Web UI, CLI and tests. Bringing the system up uses the image commands defined in
  ADR-007; no separate installer or orchestration mechanism is defined by the material
  available so far.
- The default Web UI run command publishes container port 8000 to host port 8000
  (`docker run -p 8000:8000 kata-tests`) and the Flask backend listens on `0.0.0.0`
  inside the container, as specified by ADR-007. Grids saved by the Web UI or CLI
  persist only if `/app/grids` is mounted, for example:
  `docker run -p 8000:8000 -v "$(pwd)/grids:/app/grids" kata-tests`.
- Operating system, browser support, host names outside the Docker port mapping, and
  whether the browser runs on the same machine as the Docker host are not specified
  (see Chapter 2, section 2.1). They are left open here.
- The former open point about Web UI file selection is resolved by ADR-005: the
  player enters a file name and Flask resolves it inside the `grids/` folder
  for load and save. No server-side grid state is stored between requests.
- No scaling, clustering, high availability or multi-user deployment is described;
  these are outside the kata's scope (Chapter 1, section 1.4).
