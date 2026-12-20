# 0009: Delete the Design/CAD source from the fork

**Status:** Accepted
**Date:** 2026-12-19
**Decided by:** maintainer
**Supersedes:** one clause of [0007](0007-remove-cad-tab.md), "The CAD sources stay in the fork, unbuilt". The rest of 0007 stands.

## Context

[0007](0007-remove-cad-tab.md) removed the Design/CAD tab from project builds (`SLIC3R_CAD=OFF`), but kept its source in the tree so rebases onto upstream would stay simple.

The maintainer, 2026-12-19: "I do not want the CAD part in there. There is no reason for a slicer to be bloated with CAD UI and tools. Let that be the province of proper CAD tools." Then: "remove the CAD source. It will be part of our pruning." This is goal **G4 (lean)**: features that do not serve FDM print quality are removed.

What the CAD source is, at fork `baseline-2.5.0` `5219af87`:

| Part | Paths | Size |
|---|---|---|
| CAD kernel | `src/libslic3r/CAD/` (16 files) | together with the rows below, 54 files and about 54,600 lines |
| Design tab UI, its gizmos and the MCP control socket | `src/slic3r/GUI/CAD/` (16 files, including `McpControl.*`) | |
| SolveSpace solver | `deps/SLVS/` | |
| Developer scripts | `scripts/CAD/` | |
| MCP bridge | `tools/orca_cad_mcp_bridge.py` | 1 file |
| CAD-only tests | `tests/libslic3r/test_caddocument.cpp`, `test_sketch*.cpp` (5), `test_slvs_constraints.cpp`, and their data files | |
| Design doc | `docs/HLSD/design-tab.md` | |
| Build switch and gates | `SLIC3R_CAD` in `CMakeLists.txt`, `deps/CMakeLists.txt`, `src/libslic3r/CMakeLists.txt`, `src/slic3r/CMakeLists.txt`; `#ifdef SLIC3R_CAD` blocks in 11 source files (21 in `MainFrame.cpp`) | |

The MCP control socket (`McpControl.hpp:4-6`) "lets an external MCP bridge drive and perceive the Design tab". It has no other use, so it goes with the tab. The "MCP server" line in the [PrusaSlicer 3.0 comparison](../base-comparison-prusaslicer-3.0.md) refers to this socket.

## Decision

**Delete the CAD source from the fork**, as part of the pruning milestone (goals M3 / G4):

- delete the paths in the table above;
- remove the `SLIC3R_CAD` option, keep the code of each `#else` branch, and drop each `#ifdef SLIC3R_CAD` branch;
- build OCCT's ModelingAlgorithms module never, rather than "when `SLIC3R_CAD` is ON".

**Still kept, from 0007:**

- **STEP import.** It is not CAD UI, and it is how many printed parts arrive.
- **3MF CAD data round-trips unchanged.** The opaque recipe (`Model::cad_recipe`, `Metadata/orca_cad.bin`) lives in `Model.*` and `Format/bbs_3mf.cpp`, not in the CAD source. It costs a string copy, and it means a project made in stock OrcaSlicer is never damaged by opening and saving it here. 0007's required round-trip test still applies.
- **Mesh tools that are not CAD**: cut, emboss/text, SVG, texture displacement, mesh boolean on imported meshes (`src/slic3r/GUI/Gizmos/GLGizmo{Cut,Emboss,SVG,TextureDisplacement,MeshBoolean}.cpp`). They work on meshes on the plate, not on a parametric model. Each can get its own keep/remove decision.

## Alternatives considered

- **Keep the source unbuilt** (0007 as written). Cheapest to rebase, but the code remains in the tree, the review surface and the audits. The maintainer rejected it.
- **Delete only the UI and keep the kernel** for a possible later use. There is no later use that fits the product. Rejected.
- **Drop the 3MF recipe pass-through too.** It would lose data in users' files, and it is not CAD code. Rejected.

## Consequences

- Each rebase onto upstream gets modify/delete conflicts wherever upstream changes the deleted files. They are resolved by keeping the deletion. Upstream edits near a removed `#ifdef SLIC3R_CAD` block in shared files (`MainFrame.cpp`, `Plater.cpp`, `GLCanvas3D.cpp` and others) conflict and need hand merging. This cost is the reason 0007 kept the source. The maintainer accepts it.
- SLVS leaves the repository, not just the build. Its [review](../slvs-provenance-license-review.md) stays as a record.
- The use map and the vendored-source and patch inventory must drop the CAD rows once the deletion lands.
- Upstream CAD fixes can no longer be taken.
- Validation: the app and tests build on Linux with no `SLIC3R_CAD` anywhere in the build files (`git grep SLIC3R_CAD` finds only historical documents); the STEP tests and the orca-test-repo regression suite pass; a 3MF with a CAD recipe still round-trips byte-for-byte.

## Revisit when

- the project decides it wants built-in modelling in the slicer. Rebuilding it would mean taking it back from upstream.
