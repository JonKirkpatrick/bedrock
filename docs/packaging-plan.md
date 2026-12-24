# Packaging Plan and Requirements

> **Status:** Planning and tool evaluation; no packaging backend selected  
> **Last updated:** 2026-12-24  
> **Scope:** Native application distribution for applications created from the Bedrock template

## 1. Purpose

Bedrock's packaging work is intended to establish a reusable, low-friction path for turning an application created from the template into an installable desktop application on macOS and Linux.

The objective is not merely to package the Bedrock example. The objective is to make packaging a standard capability inherited by **every application created from Bedrock**.

A developer should be able to create an application from the template, implement its functionality, configure its identity and application-specific resources, and invoke a documented packaging command. In the ordinary case, they should not need to understand or modify the underlying packaging machinery.

Packaging is therefore part of the template's developer experience and architecture, not a one-off release script for this repository.

## 2. Design principle

**Packaging should be inherited, not reinvented.**

Bedrock should own the recurring platform-specific work: preparing the Python application, collecting and locating resources, invoking the packaging backend, and producing predictable distributables.

Each derived application should supply its own identity, presentation assets, application code, and additional dependencies. Application-specific requirements should be expressed through documented configuration and extension points rather than edits to Bedrock's packaging implementation.

The packaging interface should be consistent across supported platforms even where the underlying build tools and output formats differ.

The implementation should remain deliberately small. We should not build a packaging framework, plugin system, or elaborate abstraction before a concrete application requirement demonstrates the need.

## 3. Target platforms and deliverables

The initial platform targets are:

| Platform | Initial distribution target | Status |
|---|---|---|
| macOS | Native `.app` bundle, with a distributable container such as `.dmg` considered | To investigate |
| Linux | AppImage or another suitable portable application format | To investigate |

These are candidate formats, not final commitments. The packaging investigation should compare practical build, runtime, dependency, installation, and distribution characteristics before selecting them.

Builds should initially be performed and validated on their target operating systems unless investigation demonstrates a reliable alternative. Cross-compilation should not be assumed.

Linux distributions differ in their native library and desktop integration conventions. A portable format may not eliminate every host dependency, particularly for GTK and WebKitGTK. The project must document any runtime prerequisites and avoid claiming broader compatibility than has been tested.

Windows is outside the initial support commitment. It should only be advertised as supported after implementation and platform validation.

## 4. Developer-facing packaging contract

The desired ordinary workflow is intentionally small:

1. Create a repository from the Bedrock template.
2. Configure the application's identity and metadata.
3. Implement the application's frontend, backend, and domain functionality.
4. Add application-specific dependencies and resources using the documented conventions.
5. Run one documented Bedrock packaging command for the current platform.
6. Retrieve the resulting distributable from a predictable output directory.

The exact command and configuration format remain open until the packaging technology has been evaluated. A command such as `python -m build_tools.package` is illustrative only, not a prescribed interface.

The packaging command should provide useful diagnostics, fail clearly when prerequisites are missing, and avoid requiring developers to manually assemble platform bundles.

### 4.1 Configuration

Packaging metadata should be declared in one clear, documented location and reused wherever possible. The desired configuration includes:

- Application name and stable identifier.
- Application version.
- Publisher or developer identity where relevant.
- Application description.
- Application icon and other platform-specific presentation assets.
- Optional packaging settings needed for platform integration.

The existing runtime identity already establishes application name and identifier conventions. The packaging design should build on those conventions rather than create competing sources of truth.

The exact relationship between runtime identity and build-time metadata must be decided during implementation. Build-time metadata should not depend on mutable environment settings in ways that make release output ambiguous. The derived application's `[project].version` remains its application version; the Bedrock template baseline version is provenance metadata, not the packaged application's release version.

### 4.2 Application resources

The packaged application must include all resources needed at runtime, including:

- Bedrock runtime code.
- Application backend code and modules.
- Frontend HTML, CSS, JavaScript, and other static assets.
- Application-specific assets such as images, fonts, models, or data files that are intended to ship with the application.
- Required metadata and platform resources.

Resource lookup must work in both development and packaged environments. Runtime code must not assume that the current working directory is the repository root or that resources are writable.

The packaging conventions should distinguish:

- **Bundled resources:** read-only resources shipped with the application.
- **User data:** persistent, writable application data.
- **Configuration:** user- or machine-specific configuration.
- **Cache and logs:** writable runtime locations.

The existing `AppPaths` and platformdirs conventions are the starting point for writable locations. Packaged resources must not be written into the installation bundle.

### 4.3 Dependencies

The packaging process should automatically collect ordinary Python application dependencies from the project's declared dependency configuration.

It must also account for dependencies that are not ordinary Python modules:

- Native shared libraries and frameworks.
- PyWebView's platform-specific GUI backend.
- GTK and WebKitGTK on Linux.
- Operating-system-provided frameworks and services on macOS.
- Dynamically loaded modules or resources that a packaging tool may not discover automatically.

The design should classify dependencies as:

1. Bundled with the application where redistribution and technical constraints permit.
2. Supplied by the packaging/build environment and incorporated into the distributable.
3. Supplied by the target operating system and documented as a runtime prerequisite.
4. Application-specific dependencies requiring an explicit configuration or build hook.

The goal is automatic handling of the common case, not an unrealistic promise that every third-party native dependency can be discovered and bundled without intervention.

### 4.4 Customization and extension

A derived application should be able to customize its own metadata, icons, resources, and dependency handling without modifying Bedrock's packaging implementation.

Where automatic discovery is insufficient, the packaging system should provide documented extension points. These should be narrow and explicit rather than requiring developers to maintain a fork of generic packaging scripts.

Any customization mechanism should be tested against the template workflow so that it remains available to applications created from the repository template. Do not introduce extension machinery speculatively; establish the ordinary path first and add only the hooks that real requirements demand.

## 5. Architectural responsibilities

Packaging and runtime execution have related but distinct responsibilities.

- **Runtime infrastructure** knows how to start and operate an application.
- **Packaging infrastructure** knows how to transform that application into a platform-specific distributable.

Packaging code should not become a runtime dependency of the installed application unless a concrete requirement justifies it.

The packaging machinery must be included in the Bedrock template repository so that a derived application can package itself independently. It must not rely on the original Bedrock repository being present on the developer's machine or on an unpublished local tool installation.

A platform-neutral developer-facing command may dispatch to platform-specific build implementations. The internal directory structure and choice of packaging backend are intentionally undecided.

Bedrock is a GitHub template repository, not a separately distributed framework package. The packaging workflow must therefore be present in each repository created from the template; it cannot depend on a centrally installed Bedrock packaging service.

## 6. Runtime behaviour that packaging must preserve

Packaging must not weaken or bypass the existing runtime design.

A packaged application must continue to:

- Start the local FastAPI/Uvicorn backend and PyWebView desktop window correctly.
- Bind the backend to loopback rather than expose it to the LAN by default.
- Serve the correct frontend resources from the packaged application.
- Use per-user writable configuration, data, cache, and log directories.
- Keep persistent user data separate from installed application files.
- Preserve startup readiness checks, runtime supervision, and bounded shutdown behaviour.
- Report startup and shutdown failures clearly.
- Launch independently of the developer's virtual environment, repository checkout, and current working directory.

The packaged application should not require a separately installed Python interpreter or project virtual environment if the selected distribution format is intended to be self-contained. Any unavoidable host prerequisites must be explicit.

## 7. Build and distribution considerations

The packaging process should be repeatable and should produce identifiable outputs in a predictable location, such as a dedicated `dist/` directory.

The investigation should consider:

- Whether builds must run natively on each target operating system.
- Reproducibility and control of Python and native dependency versions.
- Clean build environments and isolation from developer-machine state.
- Build logs and actionable error reporting.
- Application icons, metadata, and desktop integration.
- macOS code signing and notarization requirements for distribution beyond local testing.
- Linux runtime-library compatibility and desktop integration.
- Whether a single portable Linux format is sufficient initially or whether a package-manager format should follow.
- Versioning and release artifact naming.
- Uninstall behaviour and the separation of installed files from persistent user data.

Signing, notarization, automatic updates, and polished installer experiences are not prerequisites for the first proof of concept. They should be considered in the longer-term distribution plan.

## 8. Candidate tooling and investigation

No packaging technology has been selected.

PyInstaller is an initial candidate because it can bundle Python applications and dependencies, but it does not by itself settle native GUI dependency distribution or all platform-specific integration concerns.

Briefcase and other platform-specific approaches may also be worth evaluating. The choice should be driven by the developer experience and the runtime requirements above, not by the ease of packaging the current example alone.

The investigation should compare candidates against at least these criteria:

- Compatibility with PyWebView and the chosen GUI backend on each platform.
- Reliable inclusion and resolution of frontend and application resources.
- Handling of Python dependencies and dynamically loaded modules.
- Handling and disclosure of native dependencies.
- Ability to produce the desired platform artifacts.
- Suitability for automation and repeatable builds.
- Ease of customization by derived applications.
- Maintenance burden and quality of documentation.

A proof of concept should be built before committing to a packaging architecture. Avoid selecting a tool solely because it produces a successful build on the development machine; installed-artifact behaviour and the repeatability of the derived-app workflow are the deciding criteria.

## 9. Validation strategy

### 9.1 First proof of concept

Use the current minimal Bedrock application as the first packaging target. Do not add unrelated application functionality merely to make the packaging experiment interesting.

For each platform, verify that the packaged artifact:

1. Can be installed or extracted using the intended user workflow.
2. Launches without a development environment or repository checkout.
3. Opens the native application window.
4. Loads the packaged frontend correctly.
5. Communicates with the local backend.
6. Resolves and creates the expected per-user writable directories.
7. Writes logs to the expected location.
8. Shuts down cleanly when the window closes.
9. Can be launched again after a normal shutdown.
10. Does not depend on the build machine's current working directory or incidental files.

Test from a clean environment where practical, rather than relying only on the machine used to build the artifact.

### 9.2 Template reusability test

A successful build of the minimal example is necessary but not sufficient.

Before treating the packaging system as a reusable Bedrock capability, validate it against a second, meaningfully different application created from the template. That application should introduce some additional Python dependencies, extra static assets, and application-specific configuration.

The second application should be packageable through the same documented workflow without modifying Bedrock's generic packaging implementation. Any exceptional requirements should be handled through the documented extension mechanism.

### 9.3 Ongoing regression checks

Packaging validation should eventually become part of a repeatable release or CI workflow where practical. Native GUI and operating-system integration checks may still require platform-specific runners or manual smoke tests.

Build success alone is not proof of a functioning distributable. Installed-artifact runtime testing is required.

## 10. Non-goals for the initial packaging stage

The first packaging milestone is not intended to solve every distribution concern. The following are deferred unless the proof of concept demonstrates that they are immediately necessary:

- Automatic application updates.
- A universal installer or package manager.
- Windows support.
- Code signing and notarization as a prerequisite for local proof-of-concept builds.
- A plugin system for arbitrary packaging transformations.
- Guaranteed automatic bundling of every possible native dependency.
- A separately distributed Bedrock packaging framework.

These can be revisited when actual application and distribution requirements justify them.

## 11. Proposed implementation phases

1. **Confirm the packaging contract.** Keep the developer workflow, metadata conventions, resource layout, dependency expectations, and initial platform deliverables aligned with the requirements above.
2. **Evaluate candidate tools.** Compare the leading approaches against the contract, with particular attention to PyWebView and native dependencies.
3. **Build a minimal proof of concept.** Package the existing Bedrock example on macOS and Linux and validate the installed artifacts.
4. **Make the process reusable.** Incorporate packaging scripts, configuration conventions, and documentation into the template itself.
5. **Test a derived application.** Confirm that a second application can use the same workflow without changing generic packaging infrastructure.
6. **Harden and document distribution.** Improve clean builds, diagnostics, release outputs, and platform-specific guidance based on observed requirements.

## 12. Definition of success

The packaging work is successful when a developer can create an application from the Bedrock template, implement its functionality, configure its application-specific metadata and resources, and produce a functioning distributable for a supported platform using the documented packaging workflow.

For an ordinary application, this should not require the developer to modify Bedrock's packaging machinery or learn its underlying platform-specific implementation.

Exceptions should be supported through documented configuration or extension points.

**The central requirement is that packaging remains a capability of the template, not a special project that every derived application must repeat.**
