# Expat 2.11.0 provenance and licence review

**Status:** source, hash and licence reviewed; shipped AppImage: PENDING_RUN
**OrcaSlicer change:** [OrcaSlicer#45](https://github.com/dvystrcil/OrcaSlicer/pull/45), `deps/EXPAT/EXPAT.cmake`
**Date:** 2026-12-24
**Serves:** [OrcaSlicer#38](https://github.com/dvystrcil/OrcaSlicer/issues/38), criterion AC4
**Follows:** [expat-2.10.0-provenance-review.md](expat-2.10.0-provenance-review.md), which still describes the published releases 2.5.4-1 and 2.5.4-2

## What changed

The QFS dependency build now downloads and builds Expat 2.11.0, and no longer accepts an installed copy older than that. OrcaSlicer's `main` still pins 2.10.0 on this date. The new archive and hash are the same as in the open upstream pull request [OrcaSlicer#18401](https://github.com/OrcaSlicer/OrcaSlicer/pull/18401).

## Source and hash

| Item | Value |
|---|---|
| Upstream | https://github.com/libexpat/libexpat, tag `R_2_11_0`, released 2026-11-23 |
| Archive | `expat-2.11.0.tar.gz` from that release |
| SHA-256 in `EXPAT.cmake` | `b3e3fcbb629e4d357a9cc0af5b146b85959bcf1cefe87e529d2c0a9234be737f` |
| SHA-256 of the file we downloaded | the same |
| Digest GitHub lists for the release file | the same |

Upstream also publishes a PGP signature (`.asc`). We did not check it. No patch is applied.

## Licence

Nothing changed from 2.10.0:

- `COPYING` (MIT) and `AUTHORS` are byte for byte the same as in 2.10.0.
- `lib/` has the same 37 source files (`.c` and `.h`), with the same licence blocks. 36 carry the MIT permission text.
- The other one, `lib/siphash.h`, is still public domain under CC0 1.0.

The archive adds a small tool (`gennmtab/`) and test files. We build neither.

## Security

None of the three CVEs fixed in 2.11.0 reaches QFS as we build it. So the published releases with 2.10.0 are not exposed to them either.

| Fix in 2.11.0 | Does it concern us? |
|---|---|
| CVE-2026-134703, broken UTF-16 text passed to the program's handlers | No. The fault is in the converter that writes UTF-16 output, which Expat uses only when built with 16-bit characters. We build with `char` |
| CVE-2026-124317, overread in the unknown-encoding decoder | No. It needs `XML_SetUnknownEncodingHandler`. The slicer never calls it. wxWidgets does, inside `wxXmlDocument`, but the slicer's sources do not use that class |
| CVE-2026-128241, symlink attack in the `xmlwf` tool | No. We do not build the tool |
| `-fno-strict-aliasing` brought back to avoid miscompiled code | Yes, as hardening. On Linux, the build options from `EXPAT.cmake` keep the flag. MSVC-style compilers do not take it |

How the first row was checked: we built both versions with 16-bit characters and gave them the input from Expat's own regression test. 2.10.0 passed a broken character to the handler and 2.11.0 did not. Built with `char`, as we do, neither version did so for 22,176 UTF-16 inputs. This corrects the 2.10.0 review, which answered "possibly".

Upstream says that Expat still has unfixed, non-public security issues ([libexpat#1160](https://github.com/libexpat/libexpat/issues/1160)). Expect more updates.

## Still open

1. The PGP signature is not checked.
2. The Flatpak manifest has the new pin, but the project has not built a Flatpak.

This is a technical source and licence review, not legal advice.
