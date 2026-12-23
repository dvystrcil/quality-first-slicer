# Quality-First Slicer

> **Active again (2026-12-19).** The project paused on 2026-11-27 over the OCCT licence question: eight OCCT 8.x `TKGeomBase` files have a header that forbids giving them to third parties. [Decision 0008](docs/decisions/0008-occt-7.6.1-until-8x-source-cleared.md) builds against OCCT 7.6.1, which does not contain those files, so work resumed. [#62](https://github.com/dvystrcil/quality-first-slicer/issues/62) stays open until OCCT 8.x source can be redistributed.

A quality-first, general-purpose FDM slicer built on the OrcaSlicer foundation.

The project aims to combine OrcaSlicer's practical workflow and broad printer support with a conservative, evidence-driven approach to print quality, reliability, and sensible defaults.

## Why

OrcaSlicer is becoming bloated and is putting up walls around user data: synced profile storage works only through its own hosted service. PrusaSlicer slices fast and produces accurate G-code, but its interface feels decades old. Both offer fine-grained control, yet ship questionable defaults; one example is arc fitting enabled in vendor profiles for modern Klipper printers, which gain nothing from it. This project aims for OrcaSlicer's workflow with PrusaSlicer-grade G-code and defaults you can trust. See [the product vision](docs/product-vision.md#why-this-project-exists).

The name says the goal. We did consider sea animals: see [decision 0011](docs/decisions/0011-keep-the-name-qfs.md).

## Project goals

- Keep profiles and settings under the user's control: local-first, with no dependency on any single vendor's cloud for storing or syncing them.
- Stay lean: remove or make optional the features and dependencies that do not serve FDM print quality.
- Match PrusaSlicer-grade G-code accuracy, using it as an external benchmark.
- Choose defaults for the target firmware (Klipper/Kalico first), not for decade-old controllers. Every default must have documented rationale and evidence.
- Prioritize reliable, repeatable print quality over headline print speed, and accurate G-code over faster slicing.
- Make strong defaults work well without requiring extensive manual tuning.
- Keep advanced controls available through progressive disclosure.
- Support a broad range of FDM printers and firmware, including Klipper-based machines and Bambu printer profiles.
- Validate slicing behavior with reproducible tests, independent G-code analysis, and physical prints where hardware is available.
- Keep the core slicer useful offline; network and vendor integrations remain optional.
- Preserve upstream attribution and license obligations.

## Supported platforms

Linux x86_64 (AppImage) and Windows x64. macOS is not supported, because the project cannot test it. Linux arm64 (e.g. Raspberry Pi) and Flatpak may come later. See [decision 0001](docs/decisions/0001-supported-platforms.md).

## Development status

**Early development.** The work is split across two repositories:

- **[dvystrcil/OrcaSlicer](https://github.com/dvystrcil/OrcaSlicer)** holds the code. Work on branch `baseline-2.5.4` (OrcaSlicer v2.5.4). Code issues and pull requests go there.
- **This repository** holds the vision, goals, decision records and audit tools. Questions about direction, defaults and dependencies go here.

Landed so far: a reproducible Linux baseline build in CI with unit tests, the Design/CAD source deleted ([0009](docs/decisions/0009-delete-cad-source.md)), and per-filament caps for outer-wall speed and acceleration ([0010](docs/decisions/0010-filament-level-feature-overrides.md)).

## Engineering approach

- Test-driven development: establish a failing, explicit test before changing behavior.
- Compare against known-good baselines.
- Use repeatable scripts and machine-readable evidence where possible.
- Test through real downstream consumers when integration behavior matters.
- Record acceptance criteria before substantial work and close with evidence for each criterion.
- Preserve contributor changes, comments, and review history.
- Treat physical print results as the authority for print-quality claims.

See [AGENTS.md](AGENTS.md) for contributor and AI-agent instructions. The project decisions and rationale will be recorded in [docs/](docs/).
