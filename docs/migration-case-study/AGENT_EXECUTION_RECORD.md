# Agent Execution Record

## Agent and execution benchmark

| Metric | Recorded result |
|---|---:|
| Agent | MAI Code 2 |
| Reasoning setting | Extra High |
| Credits consumed | 91.2 |
| Wall-clock elapsed time | 31 minutes, 42 seconds |
| Automated tests at completion | 106 passed |
| Lint | Ruff checks passed |
| Native packaging exercised | Linux |
| Changes to Bedrock during migration | None |

**Timing qualification:** the 31m42s is elapsed wall-clock time, not measured active execution time. It includes intervals when the agent was waiting for the owner's approval to proceed with an operation because the owner was away. Active agent processing time was not separately measured and should not be inferred from this figure.

The credit figure is the reported consumption for this migration run. It is a useful baseline for a future comparison, but it is not by itself a general cost estimate for other applications, agents, reasoning settings, or environments.

## How the task was delegated

The migration was assigned to MAI Code 2 in the disposable `bedrock-test-app` repository. The agent was given a detailed written brief rather than a short instruction to "port this app." The brief established:

- the template, target, and reference repositories;
- the intended application outcome and feature inventory;
- a firm boundary prohibiting changes to the Bedrock source repository;
- the architectural division between Bedrock infrastructure and application-owned behaviour;
- explicit handling rules for authorized private migration data;
- required baseline checks, incremental engineering practices, and validation;
- four required living engineering records: migration plan, migration log, gap analysis, and validation report;
- completion criteria requiring evidence rather than broad claims of success.

The agent was instructed to inspect the repositories and their instructions before implementation, verify actual files rather than rely on assumptions, and use the disposable target to document suspected Bedrock gaps instead of making speculative framework changes.

## How the work was engaged with

The owner supplied the task framing, repository boundaries, data-handling authorization, and review/approval decisions. MAI Code 2 performed the repository reconnaissance, implementation, test adaptation, browser and desktop validation, packaging work, and preparation of the engineering reports.

Some operations required owner approval. When an approval request remained unanswered because the owner had stepped away, the agent paused until permission was granted. This affected elapsed time but is not evidence of additional implementation work.

The interaction model was therefore a supervised engineering delegation: the agent had substantial autonomy inside a disposable repository, while the owner retained control over sensitive data boundaries, operations requiring approval, and the decision to change the actual template.

## What the agent had to reason about

This was not a mechanical framework-to-framework conversion. The agent had to determine, from the code and documentation, which responsibilities should move and which should remain:

- Resume-specific YAML schemas, matching, selection, gap analysis, sidecar fingerprints, LaTeX rendering, PDF compilation, and UI behaviour remained application-owned.
- FastAPI application integration, packaged frontend resources, local server lifecycle, desktop launch, identity, writable paths, and packaging were supplied by Bedrock.
- External requirements such as LuaLaTeX and Linux GTK/WebKitGTK were treated as host/toolchain prerequisites rather than template defects.
- Two concrete friction points were recorded in the gap analysis rather than hidden or addressed by modifying Bedrock during the test.

The unusual combination of technologies in both projects made repository-level inspection and boundary identification central to the task. The individual technologies are established; the exact architecture and the way the two projects fit together should not be treated as a familiar stock template.

## Benchmark limitations and future comparisons

This was one run using MAI Code 2 at Extra High reasoning. There is no controlled comparison against another agent, a lower reasoning setting, or a manual migration. The elapsed-time measure includes approval waits, and the credit figure does not distinguish analysis, tool use, implementation, or idle time.

A future comparison should keep the task scope and acceptance criteria as similar as possible and record, separately where available:

- credits consumed;
- active execution time and wall-clock elapsed time;
- time waiting for owner approval;
- tests and validation completed;
- number and severity of defects or gaps found;
- amount of template-specific code or configuration that had to be changed.

The present result is a useful first benchmark, not a statistically general conclusion about agent productivity.
