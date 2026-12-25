# Bedrock Migration Experiment — Protocol and Scope

## Purpose

Evaluate whether Bedrock can serve as reusable application infrastructure for a substantial, independently developed application with a distinctive architecture. The experiment was designed to test more than template initialization: an agent had to understand both projects, identify their boundaries, preserve application behaviour, and use Bedrock without quietly modifying the template to accommodate the migration.

## Repositories

- **Template under evaluation:** [JonKirkpatrick/bedrock](https://github.com/JonKirkpatrick/bedrock)
- **Disposable migration target:** [JonKirkpatrick/bedrock-test-app](https://github.com/JonKirkpatrick/bedrock-test-app)
- **Reference application:** [JonKirkpatrick/Resume-Builder](https://github.com/JonKirkpatrick/Resume-Builder)

The migration target was deliberately separate from the public template. It could be restructured and changed freely without risking the template repository.

## Experimental constraints

1. Treat the task as a real application migration, not a demonstration or file-copy exercise.
2. Do not modify Bedrock during the experiment. Any suspected template deficiency must be evidenced and recorded in the disposable target for separate review.
3. Preserve useful Resume-Builder behaviour and its user-facing workflows.
4. Keep the application responsible for its own domain model, routes, UI, and application-specific dependencies. Reuse Bedrock for recurring desktop/runtime infrastructure.
5. Establish and record clean baselines before implementation.
6. Work incrementally and keep the migration plan, engineering log, gap analysis, and validation report current.
7. Distinguish template defects from ordinary application integration, external toolchain requirements, and environment limitations.
8. Do not claim platform or workflow validation that was not actually performed.

## Data handling

The disposable target contained explicitly authorized private YAML assets for local migration and validation. Their use was confined to that private target. No private values were to be copied into documentation, logs, screenshots, source fixtures, distributions, commits, or the public Bedrock repository. Automated tests used synthetic fixtures; private content was used only for local validation. The public template case-study materials preserve outcomes and methodology, not private content.

## Execution sequence

The agent was directed to:

1. Read the target repository's agent instructions and inspect Bedrock's README, architecture, and relevant implementation.
2. Inspect the reference application, tests, dependencies, and runtime assumptions.
3. Record the initial commit and working-tree state, then run baseline tests on both projects.
4. Initialize the disposable target with the intended application identity using Bedrock's documented initializer.
5. Write a migration plan and map reference responsibilities to Bedrock integration points.
6. Port application-owned backend/domain logic, frontend resources, and data/configuration.
7. Adapt inherited tests and add migration-specific tests without weakening meaningful coverage.
8. Exercise browser and native desktop workflows, PDF generation, shutdown/relaunch, Python distributions, and native packaging where the environment allowed.
9. Record concrete strengths, gaps, workarounds, and unverified areas.
10. Review the final diff and privacy boundary before reporting completion.

The sequence was allowed to change when repository evidence justified it, provided material deviations were documented.

## Why the target was a meaningful test

Neither project is a generic example application. Bedrock is a purpose-built desktop application foundation combining Python packaging, FastAPI, Uvicorn, PyWebView, a browser frontend, explicit local-server lifecycle management, packaged resources, and per-user paths.

Resume-Builder is similarly specific: YAML resume/profile content and domain logic are presented through a browser UI hosted by a local FastAPI/Uvicorn backend, while LuaLaTeX performs document typesetting and PDF generation. Each component is established technology; the overall composition is not a standard framework recipe.

The experiment therefore tested whether the agent could reason from the actual repository structures and responsibilities rather than assuming a familiar end-to-end architecture.
