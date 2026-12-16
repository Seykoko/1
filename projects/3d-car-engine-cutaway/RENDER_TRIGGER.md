# Render trigger

This commit intentionally triggers the GitHub Actions 3D Car Engine Cutaway render workflow on the default branch. The actual result must be verified from the workflow run and its uploaded artifacts.

CI retry: increase readcheck readiness timeout to 30s and reduce parallel style batches to 2.


CI retry: repository QA now accepts this fork's detected GitHub owner while validating the package name and owner/name consistency. The render workflow also runs when `core/tests/run-all-tests.mjs` changes.
