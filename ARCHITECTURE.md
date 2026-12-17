# Bedrock Architecture

> **Status:** Initial draft — architectural direction, not yet an implementation contract  
> **Last updated:** 2026-12-17

Bedrock is a reusable project template for building cross-platform desktop applications with Python, FastAPI, PyWebView, and standard web technologies.

Its purpose is to provide a dependable foundation: establish the recurring desktop-application infrastructure once, so that each application can concentrate on its own behaviour and user experience.

This document records the decisions and intended boundaries that will guide the first implementation. Some details remain open and should be settled through implementation and testing.

## 1. Goals and non-goals

### Goals

Bedrock should provide a working starting point for desktop applications that:

- Run in a native desktop window provided by PyWebView.
- Use FastAPI as a required local application backend.
- Build their user interface with HTML, CSS, and JavaScript.
- Communicate between frontend and backend through a clearly defined local HTTP API.
- Target macOS and Linux initially.
- Have predictable startup, shutdown, configuration, logging, and filesystem behaviour.
- Can be developed, tested, packaged, and distributed using documented conventions.
- Can be instantiated as independent projects from the Bedrock GitHub template repository.

The template should be small enough to understand and modify. It should favour straightforward components and explicit boundaries over unnecessary abstraction.

### Non-goals

Bedrock is not intended to be:

- A general-purpose web application framework or hosted web service.
- A separately distributed Python framework package, at least initially.
- A frontend framework or component library.
- A game engine, rendering framework, or simulation runtime.
- A prescribed persistence layer or database solution.
- A mechanism for dictating the domain model or business logic of applications built with it.

Applications may introduce these capabilities when needed, but they do not belong in the core template by default.

## 2. Architectural principles

### 2.1 Infrastructure belongs to Bedrock; behaviour belongs to the application

Bedrock owns the recurring mechanics of running a desktop application. The application owns what that application actually does.

| Bedrock provides | Each application provides |
|---|---|
| Desktop window and launch lifecycle | Application identity and presentation |
| FastAPI server startup and shutdown conventions | API routes and business logic |
| Frontend asset-serving conventions | HTML, CSS, and JavaScript functionality |
| Configuration-loading conventions | Application-specific settings and defaults |
| Standard locations for application data and logs | Data formats, persistence, and domain resources |
| Logging setup and lifecycle hooks | Meaningful application log events |
| Packaging and installation conventions | Application-specific assets and metadata |
| Testing structure and development workflow | Tests for application behaviour |

The template should expose clear integration points rather than require applications to modify infrastructure code for ordinary use.

### 2.2 Keep boundaries explicit

The desktop launcher, backend, and frontend are separate responsibilities, even if distributed together as one application.

- **Desktop layer:** creates and manages the native window.
- **Backend layer:** provides local services, application APIs, and appropriate operating-system integration.
- **Frontend layer:** owns presentation, interaction, and client-side application state.

The frontend should not depend on Python for every operation. It should be able to perform substantial work locally and call the backend when it needs services or resources that belong there.

### 2.3 Prefer dependable, understandable technology

The initial stack is intentionally conventional:

- Python for application services and integration.
- FastAPI for the local HTTP API.
- Uvicorn as the ASGI server.
- PyWebView for the desktop window.
- HTML, CSS, and JavaScript for the frontend.

No frontend framework is required. An application can introduce one if its complexity warrants it.

### 2.4 Avoid premature generalization

Bedrock is a project template, not an attempt to anticipate every possible desktop application. Design for known requirements, keep extension points understandable, and validate abstractions by building real applications.

## 3. Runtime architecture

The intended runtime relationship is:

    +------------------------------------------------------+
    |                  Desktop Application                 |
    |                                                      |
    |  +----------------------+    +--------------------+  |
    |  |      PyWebView       |    |   Python Runtime   |  |
    |  |                      |    |                    |  |
    |  |  +----------------+  |    |  +--------------+  |  |
    |  |  | HTML / CSS /   |  |    |  |   FastAPI    |  |  |
    |  |  | JavaScript     |<------->|   + Uvicorn   |  |  |
    |  |  +----------------+  | HTTP|  +--------------+  |  |
    |  +----------------------+    +--------------------+  |
    |                                                      |
    |       Application data, configuration, logs         |
    +------------------------------------------------------+

This is a conceptual view. The implementation must determine the appropriate process and threading arrangement for PyWebView and Uvicorn on each supported platform.

### 3.1 Startup

The desktop launcher coordinates application startup:

1. Load application configuration and resolve required filesystem locations.
2. Initialize logging and other process-wide infrastructure.
3. Start the FastAPI application using Uvicorn.
4. Bind the server to the loopback interface only.
5. Determine the local address and port used by the server.
6. Wait for the backend to become ready, with a bounded timeout and useful failure reporting.
7. Create the PyWebView window pointed at the local application frontend.

The launcher should fail clearly if the backend cannot start or become ready. It should not leave an orphaned server process behind after a failed launch.

### 3.2 Local server and networking

The backend is a local service belonging to the desktop application, not a remotely accessible service.

- Bind to loopback (for example, 127.0.0.1), never to all network interfaces by default.
- Do not assume that a fixed port will always be available.
- Prefer selecting an available port at startup and communicating the resulting origin to the desktop window.
- Do not assume that the presence of an HTTP server on a port proves that it belongs to this application.
- Treat local HTTP endpoints as an application boundary, not as a security boundary against other processes running under the same user account.

The exact port-allocation and server-ownership mechanism remains an implementation decision. It must avoid collisions and ensure shutdown only stops resources owned by the current application instance.

### 3.3 Frontend and backend communication

The frontend communicates with FastAPI through HTTP endpoints on the local server.

The template should establish:

- A single, documented API base-URL convention.
- A small frontend API module rather than scattered, hard-coded endpoint strings.
- Consistent request and response handling.
- A consistent representation of errors.
- A clear separation between transport code and user-interface behaviour.

The application should not rely on undocumented PyWebView internals or direct Python calls from JavaScript as its default application API. PyWebView's JavaScript bridge may be used where native integration genuinely requires it, but HTTP should remain the ordinary frontend/backend interface.

### 3.4 Development mode

The application should be runnable during development without requiring every iteration to go through a packaged desktop installation.

Development mode may provide separate frontend and backend workflows, browser-based inspection, automatic reload, and more detailed diagnostics. These are development conveniences; they do not change the desktop application as the primary deployment target.

Development and production modes must be distinguishable so development conveniences are not accidentally enabled in distributed builds.

## 4. Application structure and integration points

The precise directory layout will be established during implementation. It should make the following responsibilities easy to locate:

- **Desktop:** launcher, window creation, and lifecycle coordination.
- **Backend:** FastAPI application construction, configuration, lifecycle, and application-provided routes or services.
- **Frontend:** entry point, styles, JavaScript modules, and static assets.
- **Tests:** backend unit tests, frontend tests where warranted, and desktop/backend integration tests.
- **Installer and resources:** platform-specific launchers, icons, and packaging resources.
- **Documentation and scripts:** developer instructions and repeatable maintenance tasks.

Bedrock should define a small application integration contract. At minimum, a new application should be able to supply:

- A stable application identifier and human-readable name.
- Its FastAPI routes and application services.
- Its frontend entry point and static assets.
- Application-specific configuration defaults and validation.
- Optional startup and shutdown work.
- Its packaging metadata and visual resources.

The contract should be explicit and discoverable in code and documentation. It should not require a developer to understand every internal detail of the launcher before building an application.

## 5. Configuration and filesystem

### 5.1 Configuration

Configuration should distinguish between:

- **Bedrock runtime settings:** settings required to operate the desktop infrastructure.
- **Application settings:** settings meaningful only to the application using the template.
- **Environment-specific overrides:** values that differ between development, testing, and packaged execution.

Application identity must be configuration-driven rather than embedded in infrastructure modules.

A documented example configuration should be provided. Secrets and machine-specific values should not be committed to the repository. The configuration format and precedence rules remain to be selected during implementation.

### 5.2 Filesystem locations

Applications must not assume that the current working directory is the repository root or that writable data belongs beside the installed application.

Bedrock should provide explicit, predictable locations for:

- Application resources that ship with the application.
- User configuration.
- Persistent user data.
- Logs.
- Temporary and cache data.

The implementation should follow the conventions of each operating system. Installed application resources may be read-only; user data and configuration must live in appropriate writable locations.

Temporary files must be distinguishable from persistent data. Cleanup routines must never delete user data as a side effect of ordinary startup or shutdown.

## 6. Lifecycle, errors, and background work

Bedrock should define the application lifecycle from launch through orderly shutdown.

**Startup**
- Initialize infrastructure in a known order.
- Make startup failures visible and actionable.
- Apply bounded timeouts to readiness checks.
- Clean up partially initialized resources if startup fails.

**Runtime**
- Configure logging consistently.
- Keep long-running work out of the UI event loop.
- Provide application-level integration points for background tasks.
- Ensure background work has an explicit owner and shutdown policy.

**Shutdown**
- Close the desktop window and stop the backend in a controlled sequence.
- Allow application-provided shutdown hooks to release their resources.
- Stop only server processes and resources owned by the current instance.
- Avoid deleting persistent application data.
- Handle repeated or interrupted shutdown requests safely.

The concurrency model must be tested on macOS and Linux. In particular, the implementation must respect PyWebView's platform-specific GUI requirements and avoid blocking the UI thread with server or application work.

## 7. Security considerations

Although the backend is local, it should not be treated as inherently trusted or exposed without safeguards.

Initial requirements:

- Bind the server to loopback only.
- Do not expose the backend to the LAN by default.
- Validate API inputs and handle errors without leaking sensitive implementation details.
- Avoid embedding secrets in frontend assets or source control.
- Consider cross-origin requests, browser access, and local-origin behaviour explicitly.
- Do not treat an unpredictable port alone as authentication.
- Keep production configuration separate from development configuration.

The implementation should document its threat model and the limitations of relying on a local HTTP service. More demanding applications may need additional protections based on their data and capabilities.

## 8. Packaging and platform support

The initial platform targets are macOS and Linux.

Bedrock should provide repeatable conventions for preparing and launching an installed application, including:

- A native application entry point or launcher.
- Application icons and platform resources.
- A controlled Python runtime and dependency installation strategy.
- Correct resolution of installed resources and writable user directories.
- A clear uninstall story that distinguishes application files from user data.

Packaging differs between macOS and Linux and should be implemented and tested separately rather than hidden behind assumptions that both platforms behave identically.

Windows support is not part of the initial commitment. The architecture should avoid unnecessary platform-specific assumptions, but support should only be claimed after it has been implemented and tested.

## 9. Testing strategy

Bedrock itself must be testable independently of any particular application's business logic.

The initial test strategy should cover:

- Configuration parsing, defaults, and invalid values.
- Filesystem path resolution.
- FastAPI application construction and route registration.
- Backend startup, readiness, and shutdown behaviour.
- Error handling and API response conventions.
- Launcher behaviour, including startup failure and cleanup.
- Frontend/backend integration.
- Platform-specific desktop launch behaviour on supported operating systems.

Unit tests should not require opening a native window unless the behaviour under test genuinely depends on PyWebView. Desktop integration tests can be a smaller, separately identified suite.

A minimal example application should exercise the full lifecycle and serve as a smoke test for the template.

## 10. Future applications and extensibility

Bedrock should remain useful for applications with very different workloads.

One anticipated use is a graphics-intensive application with a JavaScript frontend and a C++ engine compiled to WebAssembly. That possibility informs several architectural constraints:

- The frontend must be able to perform substantial work independently of Python.
- FastAPI must not be assumed to participate in a real-time rendering or simulation loop.
- The backend/frontend boundary should remain clean and technology-neutral.
- The desktop shell should not impose a particular rendering strategy.

This is a compatibility consideration, not a commitment to include game-engine code, WebGL, WebAssembly, Emscripten, or C++ in Bedrock. Such functionality belongs in a separate application or project-specific extension.

## 11. Template philosophy and evolution

Bedrock will initially be maintained as a **GitHub template repository**, not as a separately installed framework package.

A developer should be able to create a new repository from the template and adapt the application identity, frontend, backend routes, and domain logic without maintaining a separate framework dependency.

This approach favours:

- **Transparency:** infrastructure is present in the application repository.
- **Adaptability:** applications can evolve their copy when requirements diverge.
- **Low ceremony:** no separate package release and compatibility process is required.
- **Practical validation:** the architecture can be tested by building more than one application with it.

If multiple applications eventually need shared fixes or coordinated upgrades, the project can reconsider extracting a versioned package. That decision should be driven by actual reuse rather than made in advance.

## 12. Initial implementation priorities

The first implementation should proceed in roughly this order:

1. Establish the minimal runnable desktop/backend/frontend application.
2. Implement reliable startup, readiness, and shutdown coordination.
3. Establish configuration and operating-system-aware filesystem paths.
4. Define frontend/API conventions and error handling.
5. Add logging and background-task lifecycle conventions.
6. Add tests for infrastructure and a minimal example application.
7. Implement and verify macOS and Linux packaging.
8. Document how to instantiate and customize the template.

A second, meaningfully different application should be used to validate whether the abstractions are genuinely reusable.

## 13. Open decisions

The following details are intentionally not settled by this initial draft:

- The exact directory layout and application integration interface.
- Whether the backend runs in the desktop process, a dedicated thread, or a child process on each platform.
- The precise dynamic-port allocation and server-ownership mechanism.
- Configuration format, validation library, and precedence rules.
- The library or implementation used for operating-system-specific application directories.
- The Python dependency and packaging strategy for installed applications.
- The exact macOS and Linux distribution formats.
- The frontend testing approach and any build tooling.

These decisions should be resolved with small prototypes and platform tests, then recorded here or in focused supporting documents.

---

**Guiding idea:** Bedrock should be the dependable substrate beneath an application, not a framework that dictates what the application must become.
