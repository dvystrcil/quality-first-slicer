# Expat 2.10.0 provenance and licence review

> For the update to 2.11.0, see [expat-2.11.0-provenance-review.md](expat-2.11.0-provenance-review.md). It also answers the "possibly" for CVE-2026-134703 below: QFS is not affected.

**Status:** source, hash, licence and the shipped Linux AppImage reviewed
**OrcaSlicer revision:** `74449c731fb5ebcbb13dd950aa2016feef83a76c` (`v2.5.4`), `deps/EXPAT/EXPAT.cmake`
**Date:** 2026-12-22
**Serves:** [OrcaSlicer#36](https://github.com/dvystrcil/OrcaSlicer/issues/36), criterion AC5
**Replaces, from the 2.5.4 baseline on:** [expat-duplicate-vendoring-provider-review.md](expat-duplicate-vendoring-provider-review.md), which describes the two older copies in v2.4.2

## What changed

OrcaSlicer 2.5.0 carried two edited copies of Expat: `deps_src/expat` (2.2.0) and `deps/EXPAT/expat` (2.5.0). On Linux it linked the system library where there was one. [OrcaSlicer#17290](https://github.com/OrcaSlicer/OrcaSlicer/pull/17290) removed both copies.

2.5.4 requires Expat 2.10.0 or later. The dependency build downloads and builds 2.10.0 as a static library when the system does not have it. Our Ubuntu 24.04 build image has 2.6.1, so the build makes its own copy. The AppImage of [build run 51252324582](https://github.com/dvystrcil/OrcaSlicer/actions/runs/51252324582) confirms it: the program contains the text `expat_2.10.0`, and no `libexpat` file is shipped beside it.

This settles two open points of the older review for this baseline: there is one source, and it is an unmodified upstream release, not an edited copy.

## Source and hash

| Item | Value |
|---|---|
| Upstream | https://github.com/libexpat/libexpat, tag `R_2_10_0`, released 2026-11-02 |
| Archive | `expat-2.10.0.tar.gz` from that release |
| SHA-256 in `EXPAT.cmake` | `5466a341f9c692ef7a958a6881311be597f8e1ce345984cf78414f54793dea4c` |
| SHA-256 of the file we downloaded | the same |
| Digest GitHub lists for the release file | the same |

Upstream also publishes a PGP signature (`.asc`). We did not check it.

OrcaSlicer applies no patch to it.

## Licence

- `COPYING` is the MIT licence: Thai Open Source Software Center Ltd and Clark Cooper (1998–2000), Expat maintainers (2001–2025).
- All 37 source files (`.c` and `.h`) in `lib/` were checked. 36 have the MIT permission text in their header.
- The other one, `lib/siphash.h`, is dedicated to the public domain under CC0 1.0. CC0 asks for no notice, and `COPYING` does not mention it.
- We found no GPL, BSD or proprietary terms in `lib/`.

MIT is compatible with the AGPL-3.0 of the slicer. The condition is that the licence text ships with the program. `scripts/appimage_licences.py` collects the licence files of every dependency that the build makes, so it needs no new entry for Expat. The AppImage of that run has the text at `share/licenses/EXPAT/COPYING`, and the licence check reports 0 missing.

## Security

OrcaSlicer reads 3MF and AMF files with Expat, and people open such files from the internet. That is why the version matters. Upstream turned on the guard against XML entity attacks (`EXPAT_DTD` and `EXPAT_GE`), which the older Windows and macOS builds had off (OrcaSlicer 2.5.1 release notes).

**2.10.0 is not the newest release.** Expat 2.11.0 (2026-11-23) fixes three more CVEs. At the time of this review, OrcaSlicer's `main` still pins 2.10.0.

| Fix in 2.11.0 | Does it concern us? |
|---|---|
| CVE-2026-124317, overread in the unknown-encoding decoder | No. It needs `XML_SetUnknownEncodingHandler`, which the slicer never calls |
| CVE-2026-128241, symlink attack in the `xmlwf` tool | No. We do not build the tool |
| CVE-2026-134703, broken UTF-16 text passed to the program's handlers | Possibly. The file readers receive such text. We did not study what they do with it |
| `-fno-strict-aliasing` brought back to avoid miscompiled code | Possibly. 2.10.0 is built without it |

## Still open

1. Decide whether QFS moves to 2.11.0 before OrcaSlicer does.
2. Windows was not looked at. The project has no Windows build yet.

This is a technical source and licence review, not legal advice.
