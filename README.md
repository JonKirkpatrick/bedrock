# Bedrock

**A solid foundation for building desktop applications.**

Bedrock is a GitHub project template for cross-platform desktop applications built with:

- **PyWebView** for the native desktop window.
- **FastAPI + Uvicorn** for the required local backend.
- **HTML, CSS, and JavaScript** for the frontend.

The template owns the recurring application infrastructure. Each application owns its domain logic, API routes, interface, and data model.

> This repository is an early scaffold. The backend starter and project layout are in place; native launch and packaging still require platform validation.

## Project layout

~~~text
.
├── src/bedrock/
│   ├── backend/       # FastAPI application factory
│   ├── desktop/       # PyWebView launcher and local server lifecycle
│   ├── config.py      # Environment-based runtime settings
│   └── paths.py       # Per-user OS-aware writable directories
├── frontend/
│   ├── index.html
│   └── assets/
│       ├── api.js     # Frontend HTTP client
│       ├── app.js     # Frontend entry point
│       └── styles.css
├── tests/
├── ARCHITECTURE.md
└── pyproject.toml
~~~

## Development setup

Python 3.11 or later is required.

Create a virtual environment and install the project with development dependencies:

~~~bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
~~~

On Linux, PyWebView also requires a supported GUI backend and its system libraries. The GTK/WebKitGTK dependencies vary by distribution; consult the [PyWebView installation guide](https://pywebview.flowrl.com/guide/installation.html).

## Run the backend in a browser

From the repository root:

~~~bash
uvicorn bedrock.backend.app:app --host 127.0.0.1 --port 8765 --reload
~~~

Then open http://127.0.0.1:8765/. The server binds to loopback, not the LAN.

## Run the desktop application

After installing the project in the virtual environment:

~~~bash
bedrock
~~~

The launcher binds a socket to an available loopback port, starts Uvicorn in a background thread, waits for readiness, and then starts the PyWebView GUI loop on the main thread. The server is stopped when the window closes.

The launcher is an initial implementation and has not yet been validated on both target operating systems. Linux GUI dependencies and shutdown behaviour need testing on the actual target environments.

## Configuration

Runtime configuration is supplied through environment variables:

| Variable | Default | Purpose |
|---|---|---|
| BEDROCK_APP_NAME | Bedrock Example | Window and OS application name |
| BEDROCK_APP_ID | bedrock-example | Stable identifier for per-user directories |
| BEDROCK_DEBUG | false | Enable debug logging and webview debugging |
| BEDROCK_WINDOW_WIDTH | 1280 | Initial window width |
| BEDROCK_WINDOW_HEIGHT | 800 | Initial window height |
| BEDROCK_STARTUP_TIMEOUT | 10 | Backend readiness timeout in seconds |

Writable user directories are resolved with platformdirs; the application does not write user data into its installation directory. AppPaths exposes configuration, data, cache, and log locations.

## Tests

~~~bash
python -m pytest
~~~

The initial tests exercise configuration parsing, FastAPI construction, the health endpoint, and frontend asset serving. They do not launch a native window.

## Customizing the template

1. Change the default application name and identifier in the Bedrock configuration or set the corresponding environment variables.
2. Replace the starter frontend in frontend/.
3. Add application routes and services to the backend.
4. Add application-specific settings without coupling them to Bedrock infrastructure.
5. Add tests for the application's behaviour.
6. Update packaging metadata and platform resources when the packaging approach is established.

See ARCHITECTURE.md for the intended boundaries, runtime model, and open architectural decisions.
