# Bedrock Migration Experiment — Post-Mortem

**Date:** 2026-12-25  
**Agent:** MAI Code 2, Extra High reasoning  
**Result:** Successful migration and Linux packaging validation; two actionable template findings recorded.

## Executive summary

Bedrock's first substantial reuse experiment succeeded.

A meaningful application—Resume-Builder—was migrated into a Bedrock-derived repository. The resulting application preserved its core resume-content, matching, selection, gap-reporting, import/export, LaTeX, PDF, and browser workflows. It reused Bedrock's application identity, FastAPI integration, resource handling, desktop lifecycle, per-user paths, Python distribution, and native packaging infrastructure.

The final migrated application passed 106 automated tests, passed Ruff, generated a real PDF, completed browser and native Linux workflows, and launched from a copied native package outside the source checkout. The migration did not require a change to the Bedrock repository's generic packaging scripts, PyInstaller hooks, or infrastructure implementation.

The experiment also identified two concrete initializer/inherited-test friction points. They were documented as BG-001 and BG-002 in the gap analysis, with workarounds and proposed improvements. They were not concealed by changing the template during the experiment.

This is strong evidence that Bedrock can be used as a real application foundation. It is not evidence that every platform or every failure mode has been validated.

## Why this was a meaningful test

The two projects are unusual in different ways.

Bedrock is not simply a conventional web framework starter or a thin wrapper around an established desktop framework. It combines a Python application distribution, FastAPI, Uvicorn, PyWebView, a browser-based frontend, explicit local-server startup/readiness/shutdown, package-managed resources, per-user filesystem paths, and native packaging.

Resume-Builder is not a conventional desktop form application either. It combines YAML-based resume and profile data, Python domain logic, a browser frontend, a FastAPI backend served by Uvicorn, and LuaLaTeX as the document typesetting and PDF-generation engine. None of those technologies is exotic on its own. Their particular arrangement is not an obvious, stock architecture that an agent could safely assume from the brief alone.

A developer starting from the original Resume-Builder requirements might choose a different architecture entirely: a traditional web application, a native GUI toolkit, or a desktop document-generation application with a thinner interface. The existing project had already made a distinct set of architectural choices, and the migration needed to preserve them where they remained useful.

This matters because the agent could not succeed merely by recognizing a familiar framework and applying a standard migration recipe. It had to inspect the actual repositories, understand their responsibilities, and decide which parts of the application belonged in Bedrock and which did not.

We cannot establish what examples were or were not present in the model's training data. The defensible observation is narrower: the exact combination and project-specific boundaries were unusual enough that successful migration depended on understanding the supplied code and architecture, not simply assuming a conventional scaffold.

## What was migrated

The migration retained the application's important behaviours:

- YAML resume bucket and profile loading and validation;
- job-description matching, aliases, scoring, and selection limits;
- manual selection, ordering, and presets;
- gap analysis;
- JSON import/export and bucket fingerprints;
- LaTeX rendering and LuaLaTeX PDF generation;
- saved LaTeX and JSON artifacts;
- browser interface and its interactive workflows.

Application-owned logic was placed in the derived application's package. Bedrock continued to provide recurring runtime and distribution infrastructure.

## What Bedrock demonstrated

The strongest result is the boundary between reusable infrastructure and application-specific behaviour.

The migration reused:

1. **Identity and initialization.** The documented initializer established the derived package, distribution, executable, and application identity.
2. **FastAPI integration.** Resume-specific routes registered through the existing application factory.
3. **Packaged resources.** The larger frontend and public starter data were served through Bedrock's resource lifecycle.
4. **Desktop lifecycle.** The existing loopback server, readiness handling, Uvicorn worker, PyWebView window, and bounded shutdown/relaunch path were retained.
5. **Per-user paths.** Generated build files and saved resume artifacts moved to Bedrock's cache and data locations.
6. **Distribution and native packaging.** The Python wheel/source distribution and Linux native artifact were produced through the existing project workflows.

The application did not need to recreate a second server launcher, static resource server, per-user path abstraction, or generic packaging implementation. Importantly, no generic Bedrock packaging script, hidden import, or app-specific PyInstaller hook had to be added for this second application.

That is the core proposition of Bedrock: the application can remain itself while recurring desktop infrastructure is supplied by the template.

## Findings and friction

Two findings were recorded.

### BG-001 — Initializer misses bare package imports

The initializer rewrote dotted imports such as `from bedrock.config import Settings`, but missed a bare package import such as `from bedrock import runtime_resources`. After initialization, that inherited test import failed during collection. A one-line application-side correction allowed work to continue.

**Recommendation:** extend import rewriting to cover bare package imports and add regression tests for both forms.

### BG-002 — Inherited tests retain starter identity assumptions

Twelve inherited tests still expected the original `bedrock` package, distribution, executable, or macOS bundle identity, or attempted to rerun the one-time initializer on an already initialized repository. These were inherited test assumptions rather than production runtime failures.

**Recommendation:** make derived-application tests identity-driven where appropriate, and isolate initializer tests in synthetic fixtures that are intentionally initialized from scratch.

Both findings are documented in the copied [gap analysis](BEDROCK_GAP_ANALYSIS.md). The experiment deliberately left Bedrock unchanged so these findings can be evaluated and addressed separately.

## Validation outcome

| Area | Result |
|---|---|
| Baseline Bedrock-derived scaffold | 77 tests passed |
| Original Resume-Builder reference | 43 tests passed |
| Migrated application | 106 tests passed |
| Ruff | All checks passed |
| Browser workflow | Exercised |
| Real LuaLaTeX PDF generation | Successful; one-page PDF returned |
| Native Linux desktop | Launched, closed normally, and relaunched |
| Python wheel and source distribution | Built; clean-install workflow exercised |
| Native Linux package | Built and launched from outside the checkout |
| Private content | Local selection/schema validation confirmed; no private values copied into public artifacts |
| macOS validation of this migrated app | Not performed |
| Controlled backend-thread failure supervision | Not performed |

The native package was approximately 134 MB as a directory and 53 MB as a ZIP in the recorded Ubuntu 26.04 x86-64 environment. LuaLaTeX remained an external host dependency rather than a bundled component.

The validation report contains environment details and commands. Its limitations should travel with any retelling of the result: the migrated application was validated on Linux, not macOS, and the real PDF build used the fictional starter content. Private content loading and schema validation were confirmed, but the report does not establish a complete browser/PDF/save workflow using the private resume data.

## Agent execution and cost

The migration was completed by MAI Code 2 using Extra High reasoning.

| Metric | Result |
|---|---:|
| Credits consumed | 91.2 |
| Elapsed wall-clock time | 31 minutes, 42 seconds |

The elapsed time includes periods when the agent was waiting for owner approval because the owner was away. Active execution time was not measured independently. This is therefore a first benchmark for this task and configuration, not a controlled measure of processing speed or a general cost estimate.

The agent was given a detailed migration brief: inspect both projects, establish baselines, preserve the application behaviour, keep Bedrock untouched, respect explicit private-data rules, work incrementally, and produce a migration plan, engineering log, gap analysis, and validation report. The owner retained oversight of repository boundaries, private-data authorization, and approval-gated operations, while the agent performed the implementation and validation work within the disposable target.

See [the experiment protocol](EXPERIMENT_PROTOCOL.md) and [agent execution record](AGENT_EXECUTION_RECORD.md) for more detail.

## What the experiment does not prove

- It does not prove that Bedrock is defect-free; it exposed two actionable points of friction.
- It does not establish macOS compatibility for this particular migrated application.
- It does not validate every possible backend failure or GUI supervision scenario.
- It does not establish a complete private-data PDF/save workflow.
- It does not prove that the model had never encountered similar individual technologies or patterns during training.
- It does not establish a universal agent migration time or cost.

These boundaries are important. The result is meaningful precisely because the report distinguishes demonstrated behaviour from assumptions.

## Overall assessment

The experiment met its central objective: a nontrivial, idiosyncratic application was brought onto Bedrock without changing Bedrock's generic infrastructure or forcing the application into a different product architecture.

The most important success was not simply that the agent produced a working application. It was that it identified the reusable substrate, kept domain responsibilities in the application, used the template's lifecycle and packaging capabilities, and reported the rough edges it encountered.

That is a stronger test of a template than creating a fresh "Hello, World" application from it.

It also suggests a practical future workflow: build or evolve an application in the way that best serves its domain, then use an agent to migrate it onto Bedrock when a reliable, distributable desktop runtime is needed. The experiment provides an encouraging first demonstration of that possibility.

## Source artefacts

The accompanying files preserve the original migration plan, chronological log, gap analysis, validation report, and migrated application's architecture description. They were copied from the private disposable test repository into this case-study directory; private YAML values and local generated outputs were not copied.
