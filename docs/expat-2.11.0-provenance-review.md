# Expat 2.11.0 provenance and licence review

**Status:** source, hash, licence and the built Linux AppImage reviewed
**OrcaSlicer change:** [OrcaSlicer#45](https://github.com/dvystrcil/OrcaSlicer/pull/45), `deps/EXPAT/EXPAT.cmake`
**Date:** 2026-12-24
**Serves:** [OrcaSlicer#38](https://github.com/dvystrcil/OrcaSlicer/issues/38), criterion AC4
**Follows:** [expat-2.10.0-provenance-review.md](expat-2.10.0-provenance-review.md), which still describes the published releases 2.5.4-1 and 2.5.4-2

## What changed

The QFS dependency build now downloads and builds Expat 2.11.0, and no longer accepts an installed copy older than that. OrcaSlicer's `main` still pins 2.10.0 on this date. The new archive and hash are the same as in the open upstream pull request [OrcaSlicer#18401](https://github.com/OrcaSlicer/OrcaSlicer/pull/18401).

The AppImage of [build run 51729736352](https://github.com/dvystrcil/OrcaSlicer/actions/runs/51729736352) confirms it: the slicer program contains the text `expat_2.11.0`, no `libexpat` file is shipped beside it, `share/licenses/EXPAT/COPYING` is the file from the archive, and the licence check reports 71 components and 0 missing.

**The bundled Python has its own, older Expat.** `pyexpat` in the same AppImage contains `expat_2.7.4`, from the CPython source. OrcaSlicer#45 does not change it. The slicer reads 3MF and AMF files with 2.11.0. The 2.7.4 copy is used only by Python code that reads XML. We found no such code in OrcaSlicer's own `src`, `resources` and `scripts`, but a plugin could do it.

[Windows x64 run 51729732135](https://github.com/dvystrcil/OrcaSlicer/actions/runs/51729732135) found 2.11.0 too. Its portable zip has 66 components and 0 missing licences. We did not inspect the program in that zip.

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
| `-fno-strict-aliasing` brought back to avoid miscompiled code | Yes, as hardening. The build options from `EXPAT.cmake` do not drop the flag, and the compilers of our Linux and Windows builds accept it |

How the first row was checked: we built both versions with 16-bit characters and gave them the input from Expat's own regression test. 2.10.0 passed a broken character to the handler and 2.11.0 did not. Built with `char`, as we do, neither version did so for 22,176 UTF-16 inputs. This corrects the 2.10.0 review, which answered "possibly".

Upstream says that Expat still has unfixed, non-public security issues ([libexpat#1160](https://github.com/libexpat/libexpat/issues/1160)). Expect more updates.

## Still open

1. Python's own Expat 2.7.4 lacks the security fixes of later releases. It changes with the Python version, or if Python is built against our Expat. [OrcaSlicer#47](https://github.com/dvystrcil/OrcaSlicer/pull/47) moves Python to 3.12.16, which has Expat 2.9.0: see [the CPython record](cpython-pybind11-provenance-license-review.md#7-update-cpython-31216-2026-12-25).
2. The PGP signature is not checked.
3. The Flatpak manifest has the new pin, but the project has not built a Flatpak.

This is a technical source and licence review, not legal advice.
