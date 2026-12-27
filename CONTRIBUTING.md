# Contributing

Thank you for helping build a quality-first FDM slicer. Contributions should improve correctness, print quality, usability, compatibility, or maintainability without weakening the project's evidence and safety standards.

## Where things are

| What | Where |
|---|---|
| Code, code issues, code pull requests | [dvystrcil/OrcaSlicer](https://github.com/dvystrcil/OrcaSlicer), branch **`qfs`** |
| Goals, decisions, dependency and licence reviews, audit tools | this repository |
| A first issue to pick up | issues labelled [`good first issue`](https://github.com/dvystrcil/OrcaSlicer/labels/good%20first%20issue) in the fork |
| Anything that got in your way | [#74](https://github.com/dvystrcil/quality-first-slicer/issues/74), pinned; one comment per snag |

## Working on the code

These are the commands the fork's CI runs ([`linux-arc-baseline.yml`](https://github.com/dvystrcil/OrcaSlicer/blob/qfs/.github/workflows/linux-arc-baseline.yml)). Linux x86_64 is the reference platform.

1. Fork `dvystrcil/OrcaSlicer`, or ask to be added as a collaborator (see "CI on your pull request" below).
2. Branch from `qfs`.
3. Install the build prerequisites once: `./build_linux.sh -u` (asks for sudo). To skip this, add `-g` to the next steps: they then run in a Docker/Podman Ubuntu 24.04 container like the CI runner.
4. Build the dependencies, the slicer and the tests: `./build_linux.sh -dst`. The dependency build compiles every library from source, so the first run is long; later runs reuse `deps/build`.
5. Run the tests: `ctest --test-dir build/tests -C Release`. The CLI tests need the built app: add `-L RequiresApp`.
6. Open the pull request against `qfs`, and link the issue or decision it serves.

What is merged into `qfs` is in the next nightly release ([decision 0012](docs/decisions/0012-nightly-releases-and-upstream-merges.md)). The pull request title becomes a line in the release notes, so write it for a user.

The fork's [`tests/AGENTS.md`](https://github.com/dvystrcil/OrcaSlicer/blob/qfs/tests/AGENTS.md) says where a new test goes.

### CI on your pull request

The fork builds on a self-hosted runner. To keep outside code off that machine, a pull request **from another fork** skips the build and the unit tests; only the secret scan runs. The skipped jobs can look green. Two ways to get a real build:

- **Collaborators** push branches to `dvystrcil/OrcaSlicer` itself, and their pull requests build on the runner.
- **Everyone else:** paste your local `ctest` output in the pull request. After reading the change, a maintainer can copy your branch into `dvystrcil/OrcaSlicer` so the build runs there.

## Before starting

1. Read [AGENTS.md](AGENTS.md) and the relevant documentation under [docs/](docs/).
2. Check existing issues and pull requests to avoid duplicating or conflicting with active work.
3. For non-trivial changes, propose scope, alternatives, acceptance criteria, and a test plan before implementation.
4. Confirm upstream provenance and licensing before copying or adapting external code, profiles, assets, or documentation.

## Development workflow

1. Create a focused branch for one cohesive change.
2. Establish or update explicit tests before changing behavior (red → green → refactor).
3. Run the relevant baseline and focused tests; then run broader checks appropriate to the affected components.
4. Update documentation and fixtures in the same change.
5. Review the complete diff for accidental changes, lost comments, generated-file churn, secrets, and license notices.
6. Open a pull request with evidence and limitations.

## Pull request contents

A useful PR description includes:

- **Problem and intent:** what is wrong or missing, and why this change is needed.
- **Scope:** affected components and explicitly excluded work.
- **Acceptance criteria:** observable conditions for completion.
- **Implementation:** concise explanation of the approach and relevant alternatives.
- **Validation:** exact commands and observed results, including baseline results where applicable.
- **Compatibility:** affected printers, firmware, profiles, file formats, and upstream behavior.
- **Quality and safety:** implications for motion, extrusion, machine limits, and print quality.
- **Licensing/provenance:** source origin, license review, notices, and new dependencies.
- **Limitations:** untested hardware, unknown commands, or pending evidence.

## Evidence discipline

Do not describe generated G-code as physically validated unless it has been printed and inspected on the stated hardware. Clearly distinguish automated checks, community reports, project-hardware tests, and unverified behavior.

A failing check must be explained, not hidden. If a criterion remains incomplete, mark it pending rather than implying completion.
