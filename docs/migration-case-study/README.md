# Bedrock Migration Case Study

This directory preserves the evidence and post-mortem from Bedrock's first substantial application migration experiment: moving Resume-Builder into a Bedrock-derived application using MAI Code 2.

## Start here

- [Post-mortem](POST-MORTEM.md) — outcome, architectural significance, findings, validation boundaries, and assessment.
- [Experiment protocol](EXPERIMENT_PROTOCOL.md) — task framing, repository boundaries, privacy rules, and intended execution sequence.
- [Agent execution record](AGENT_EXECUTION_RECORD.md) — MAI Code 2 engagement model, reasoning setting, credits, elapsed time, and benchmark caveats.

## Original engineering artefacts

The following reports are preserved from the disposable migration target:

- [Migration plan](MIGRATION_PLAN.md)
- [Migration log](MIGRATION_LOG.md)
- [Bedrock gap analysis](BEDROCK_GAP_ANALYSIS.md)
- [Validation report](VALIDATION_REPORT.md)
- [Migrated Resume-Builder architecture](RESUME_BUILDER_ARCHITECTURE.md)

The original disposable target was `JonKirkpatrick/bedrock-test-app`; the reference application was `JonKirkpatrick/Resume-Builder`. The experiment was run against Bedrock without modifying the template repository.

## Reading the evidence

The migration reports describe what was implemented and tested in the disposable target. The validation report is authoritative for environment details and test boundaries. In particular, the migrated application was exercised on Linux; macOS validation of that application and controlled backend-thread failure supervision remain outstanding. Private resume data was not copied into this public case-study directory.
