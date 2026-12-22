# Base comparison: PrusaSlicer 3.0.0-beta1 vs the OrcaSlicer 2.5.0 baseline

**Status:** Comparison only, for [#66](https://github.com/dvystrcil/quality-first-slicer/issues/66). It makes no decision and does not change [decision 0002](decisions/0002-base-on-orcaslicer-2.5.0.md). It is not a legal determination; license facts are recorded with evidence and open questions are listed. **Nothing from PrusaSlicer is imported or approved** ([AGENTS.md](../AGENTS.md) §6).
**PrusaSlicer:** tag `version_3.0.0-beta1` = [`e45e1e9d08781ef3aac1bfaed6af4be1e14b23fb`](https://github.com/prusa3d/PrusaSlicer/tree/e45e1e9d08781ef3aac1bfaed6af4be1e14b23fb), released 2026-12-16 as a pre-release. The stable line is still 2.9.8.
**OrcaSlicer:** fork `baseline-2.5.0` = [`5219af8732`](https://github.com/dvystrcil/OrcaSlicer/tree/5219af87320e00e08c4b9a4512691aaf5f0c0700). `git diff --stat 665552c1 5219af87 -- deps deps_src` is empty, so the Orca dependency facts in the existing 2.5.0 reviews (written at `665552c1`) hold at this commit.
**Method:** shallow clone of the Prusa tag; `git grep` and file reads; GitHub license API (`repos/<o>/<r>/license?ref=<pin>`) for every GitHub-hosted Prusa dependency, with the license file's first lines read where the API said `NOASSERTION`; the OCCT `V7_6_1` archive downloaded, hash-checked and searched with `python3 -I`; the Prusa Windows release zip downloaded and hash-checked against the GitHub asset digest. Slicing in §6. Orca facts come from this repo's existing reviews unless a line is cited at `5219af87`.
**Reviewed:** 2026-12-19
**File references:** `deps/+X/…`, `bundled_deps/…` and `src/slic3r-*/…` are PrusaSlicer paths at `e45e1e9d`. `deps/X/…`, `deps_src/…` and `src/libslic3r/…` without a `+` are OrcaSlicer paths at `5219af87`.

## 1. Summary

| Question | Finding | Evidence level |
|---|---|---|
| Outbound license | Same on either base: AGPL-3.0 (Prusa `LICENSE:1-2`, Orca `LICENSE.txt:1-2`) | automated (file read) |
| **OCCT `TKGeomBase` blocker ([#62](https://github.com/dvystrcil/quality-first-slicer/issues/62)), the reason the project was paused** | **Does not apply to PrusaSlicer 3.0.** It pins OCCT `V7_6_1`; none of the eight files exists there. The only file in the archive with the "commercial software by OPEN CASCADE SAS" header is a Qt Android sample that the Prusa build does not build (§3.2) | automated (archive search) |
| Windows GMP/MPFR prebuilts | **Applies unchanged.** The committed `libgmp-10.dll` and `libmpfr-4.dll` are byte-identical to Orca's (GMP 5.0.1, MPFR 3.0.0) | automated (SHA-256) |
| FFmpeg | Does not apply: PrusaSlicer has no FFmpeg | automated (`git grep`) |
| CGAL | Applies in the same form (CGAL 5.6.2 instead of 6.2.1) | automated (pin read); package list not computed |
| Dependency count | PrusaSlicer is **not** leaner: 54 `deps/` projects (one more disabled) and 20 bundled directories, against Orca's 32 `deps/` directories and 27 vendored directories (§2) | automated (counts) |
| New Prusa-only licensing items | Eclipse Paho (EPL-2.0/EDL-1.0), libdwarf (LGPL-2.1), zstd (BSD/GPLv2 dual), Prusa's own LibBGCode (AGPL-3.0); `matdb` is downloaded **with no hash** from a Prusa URL and changed after the tag (§3.3) | automated |
| Filament overrides (#65) | 3.0 has a **general per-key override model** (`overrides_in` locations: Tool, Filament, Object, Volume, Macro). A filament can override 19 keys, but **not** outer-wall speed or acceleration. The filament *can* choose the cooling slowdown logic (§4.1) | automated (source read) |
| Matched cube slice | Both slicers show the [#65](https://github.com/dvystrcil/quality-first-slicer/issues/65) pattern: with the 8 s slowdown, the outer wall moves between ~90 and 200 mm/s from layer to layer. Prusa's `consistent_surface` behaves like Orca's `dont_slow_down_outer_wall`, a little less strongly (§6) | automated (G-code) |
| Bambu printers | Orca bundles 73 vendors including Bambu (2,516 `BBL` files). Prusa 3.0 bundles Prusa printers only, and its preset repository lists one repository, "Prusa FFF" (§4.3) | automated |
| UI | Prusa 3.0 is a from-scratch UI rewrite; G5 currently says "keep OrcaSlicer's workflow" (§4.5) | unverified (release notes, no hands-on) |

## 2. Dependency inventory (AC1)

Status: **shared** = both bases build or vendor the same upstream project (versions may differ); **Orca-only** / **Prusa-only** = only that base has it. Licenses for Prusa rows are what the cited license file says at the pin. Orca rows link to the existing review where one exists. A license name here is the file's own statement, not a conclusion about the combined work.

PrusaSlicer builds every `deps/+<Name>` directory by default (`deps/CMakeLists.txt:62-71`, `:145`, `:172-190`; `${PROJECT_NAME}_SELECT_ALL` is `ON`). A `-` prefix disables a package (`deps/-libfyaml`). Orca lists its projects in `_dep_list` (`deps/CMakeLists.txt:462-496`, see the [delta inventory](dependency-delta-2.4.2-to-2.5.0.md)).

### 2.1 External dependency projects (`deps/`)

| Component | PrusaSlicer 3.0.0-beta1 (pin, file:line) | OrcaSlicer 2.5.0 (pin, file:line) | License (file at pin) | Status |
|---|---|---|---|---|
| Blosc | c-blosc **v1.21.6** upstream tag, `deps/+Blosc/Blosc.cmake:36-37` | tamasmeszaros fork branch `v1.17.0_tm`, `deps/Blosc/Blosc.cmake:13` | BSD-3-Clause (`LICENSE.txt:1`, "BSD License") | shared |
| Boost | **1.86.0**, `deps/+Boost/Boost.cmake:20-21` | 1.84.0, `deps/Boost/Boost.cmake:43` | BSL-1.0 (`LICENSE_1_0.txt`) | shared |
| CGAL | **5.6.2**, `deps/+CGAL/CGAL.cmake:3-4` | 6.2.1, `deps/CGAL/CGAL.cmake:10` ([review](cgal-6.2.1-package-license-review.md)) | GPL-3.0+/LGPL-3.0+ by package (`LICENSE.md`) | shared |
| Cereal | **1.3.2**, `deps/+Cereal/Cereal.cmake:2-3` | 1.3.0, `deps/Cereal/Cereal.cmake:6` | BSD-3-Clause | shared |
| curl | **8.21.0**, `deps/+CURL/CURL.cmake:73-74` | 7.75.0, `deps/CURL/CURL.cmake:74` | curl license (MIT-style, `COPYING:1`) | shared |
| Eigen | **3.4.0**, `deps/+Eigen/Eigen.cmake:2-3` | 5.0.1, `deps/Eigen/Eigen.cmake:7` | MPL-2.0 (upstream; not re-read here) | shared |
| Expat | **2.8.2** release archive, `deps/+EXPAT/EXPAT.cmake:2-3` | in-tree copy `deps/EXPAT/expat` (2.5.0) plus `deps_src/expat` (2.2.0) ([review](expat-duplicate-vendoring-provider-review.md)) | MIT (`COPYING`) | shared |
| GMP | **6.2.1** source, `deps/+GMP/GMP.cmake:86-87`; MSVC: committed prebuilt DLL, `:5-14` | 6.3.0 source, `deps/GMP/GMP.cmake:66`; MSVC: committed prebuilt DLL | LGPL-3.0+ or GPL-2.0+ (Prusa ships `deps/+GMP/gmp/gmp.COPYING`) | shared |
| hidapi | **0.15.0** archive, `deps/+hidapi/hidapi.cmake:4-5` | vendored 0.9.0 in `deps_src/hidapi` ([election](hidapi-provenance-license-election.md)) | GPL-3.0 / BSD / original HIDAPI, user's choice (`LICENSE.txt:1-3`) | shared |
| libjpeg-turbo | **3.0.1**, `deps/+JPEG/JPEG.cmake:2-3` | 3.2.0, `deps/JPEG/JPEG.cmake:16` | IJG + BSD-3-Clause + zlib (`LICENSE.md`) | shared |
| libspnav | **1.2** archive, `deps/+libspnav/libspnav.cmake:6-7` | system library, optional and off in project builds ([0005](decisions/0005-3d-mouse-optional-off.md)) | BSD-3-Clause (`LICENSE`) | shared |
| MPFR | **4.2.1** source, `deps/+MPFR/MPFR.cmake:38-39`; MSVC prebuilt, `:4-15` | 4.2.2 source, `deps/MPFR/MPFR.cmake:28`; MSVC prebuilt | LGPL-3.0+ (`deps/+MPFR/mpfr/mpfr.COPYING.LESSER`) | shared |
| NanoSVG | fltk fork `abcd277e`, built, `deps/+NanoSVG/NanoSVG.cmake:7-8` | vendored SoftFever fork `863f6aa9` in `deps_src/nanosvg`; the `deps/NanoSVG` pin is never built ([review](nanosvg-nlohmann-provenance.md)) | Zlib (`LICENSE.txt`) | shared |
| nlohmann/json | **3.12.0** archive + local patch, `deps/+json/json.cmake:2-3` | vendored 3.10.4 in `deps_src/nlohmann` | MIT (`LICENSE.MIT`) | shared |
| NLopt | 2.5.0, `deps/+NLopt/NLopt.cmake:2-3` | 2.5.0, `deps/NLopt/NLopt.cmake:2` | mixed per sub-library (`COPYING:1-4`); same archive hash in both | shared |
| OCCT | **V7_6_1**, `deps/+OCCT/OCCT.cmake:5-6`, static, DataExchange module only (`:9-48`) | V8_0_1, `deps/OCCT/OCCT.cmake:33` ([check](occt-8.0.1-license-file-check.md)) | LGPL-2.1 with OCCT exception (`LICENSE_LGPL_21.txt`); see §3.2 | shared |
| OpenEXR | **3.2.10**, `deps/+OpenEXR/OpenEXR.cmake:2-3` | 2.5.5, `deps/OpenEXR/OpenEXR.cmake:16` | BSD-3-Clause (`LICENSE.md`) | shared |
| OpenSSL | **4.0.1**, `deps/+OpenSSL/OpenSSL.cmake:87-88` | 1.1.1w, `deps/OpenSSL/OpenSSL.cmake:88` | Apache-2.0 for 4.0.1 (`LICENSE.txt`); 1.1.1w is the OpenSSL/SSLeay dual license | shared |
| OpenVDB | **v11.0.0** upstream, `deps/+OpenVDB/OpenVDB.cmake:18-19` | tamasmeszaros fork `a68fd58d`, `deps/OpenVDB/OpenVDB.cmake:15` (SLA removal pending, [0003](decisions/0003-remove-sla.md)) | MPL-2.0 (`LICENSE`) | shared |
| libpng | **1.6.58**, `deps/+PNG/PNG.cmake:10-11` | 1.6.59, `deps/PNG/PNG.cmake:2` | libpng license v2 (`LICENSE:1-4`) | shared |
| Qhull | **v8.1-alpha3**, `deps/+Qhull/Qhull.cmake:11-12` | v8.0.2, `deps/Qhull/Qhull.cmake:3`, plus vendored `deps_src/qhull` | Qhull license (`COPYING.txt`) | shared |
| oneTBB | **2021.12.0**, `deps/+TBB/TBB.cmake:10-11` | 2021.5.0, `deps/TBB/TBB.cmake:11` | Apache-2.0 (`LICENSE.txt`) | shared |
| WebView2 (Windows) | added to the MSVC build, `deps/CMakeLists.txt:192-196`; headers in `bundled_deps/webview2` (`bundled_deps/CMakeLists.txt:47-50`); `WebView2Loader.dll` ships in the zip | committed `deps/WebView2/include`, `lib` | Microsoft SDK terms; no notice file found in either tree | shared |
| wxWidgets | **v3.3.4** upstream tag archive + 1 patch, `deps/+wxWidgets/wxWidgets.cmake:26-27` | Orca fork commit `b44c39c1` (3.3.2 + 4 commits), `deps/wxWidgets/wxWidgets.cmake:34-35` ([review](wxwidgets-3.3.2-fork-provenance-review.md)) | wxWindows Library Licence 3.1 (`docs/licence.txt`) | shared |
| zlib | **1.3.1**, `deps/+ZLIB/ZLIB.cmake:2-3` | 1.2.13, `deps/ZLIB/ZLIB.cmake:7` | zlib (`LICENSE`) | shared |
| Catch2 (tests) | 3.8.0, `deps/+Catch2/Catch2.cmake:2-3` | — (Orca keeps a Catch2 copy in `tests/catch2`, not reviewed here) | BSL-1.0 | Prusa-only |
| CLI11 | 2.5.0, `deps/+CLI11/CLI11.cmake:2-3` | — | BSD-3-Clause (`LICENSE:1-4`) | Prusa-only |
| cpptrace | 1.0.4 + patch, `deps/+cpptrace/cpptrace.cmake:2-3` | — | MIT | Prusa-only |
| expected (tl) | 1.1.0, `deps/+expected/expected.cmake:2-3` | — | CC0-1.0 (`COPYING`) | Prusa-only |
| fmt | 12.1.0, `deps/+fmt/fmt.cmake:2-3` | — | MIT-style (`LICENSE:1-4`) | Prusa-only |
| GLEW | 2.3.1, `deps/+GLEW/GLEW.cmake:3-4` | removed in 2.5.0 ([delta §4](dependency-delta-2.4.2-to-2.5.0.md#4-removed)) | BSD-3/MIT/Khronos (`LICENSE.txt`) | Prusa-only |
| heatshrink | 0.4.1, `deps/+heatshrink/heatshrink.cmake:2-3` | — | ISC | Prusa-only |
| Imath | 3.1.12, `deps/+Imath/Imath.cmake:2-3` | — (OpenEXR 2.5.5 carries its own IlmBase) | BSD-3-Clause | Prusa-only |
| libassert | 2.2.1, `deps/+LibAssert/LibAssert.cmake:2-3` | — | MIT | Prusa-only |
| LibBGCode | prusa3d commit `167c8e19`, `deps/+LibBGCode/LibBGCode.cmake:4-5` | — | AGPL-3.0 (`LICENSE`) | Prusa-only |
| libdeflate | 1.26, `deps/+libdeflate/libdeflate.cmake:2-3` | — | MIT | Prusa-only |
| libdwarf | 0.11.1 + patch, `deps/+libdwarf/libdwarf.cmake:7-8` | — | LGPL-2.1 for `libdwarf/` (`COPYING:1-4`) | Prusa-only |
| Lua | 5.4.8, `deps/+Lua/Lua.cmake:49-52` (three mirror URLs, one SHA-256) | — | MIT (upstream; not re-read here) | Prusa-only |
| magic_enum | 0.9.7, `deps/+magic_enum/magic_enum.cmake:2-3` | — | MIT | Prusa-only |
| matdb (data) | `https://slicer-assets.prusa3d.com/matdb.zip`, **no hash, no version**, `deps/+matdb/matdb.cmake:7` | — | **unknown**: no license file in the archive (138 JSON files, read 2026-12-19) | Prusa-only |
| Eclipse Paho MQTT C | 1.3.16, `deps/+Paho/Paho.cmake:13-14` | — | EPL-2.0 + EDL-1.0 (`LICENSE:1-4`) | Prusa-only |
| Eclipse Paho MQTT C++ | commit `5e0d1bf3`, `deps/+Pahocpp/Pahocpp.cmake:17-18` | — | EPL-2.0 + EDL-1.0 | Prusa-only |
| prusa-fdm-mixer | commit `09d372ae`, `deps/+prusa_fdm_mixer/prusa_fdm_mixer.cmake:2-3` | — | MIT | Prusa-only |
| pugixml | 1.15, `deps/+pugixml/pugixml.cmake:2-3` | — | MIT | Prusa-only |
| rapidyaml | 0.10.0, `deps/+ryml/ryml.cmake:2-3` | — | MIT | Prusa-only |
| SDL2 | 2.32.4, `deps/+SDL/SDL.cmake:4-5` | — | Zlib | Prusa-only |
| sentry-native (crash reports) | 0.10.1, `deps/+sentry/sentry.cmake:2-3`; on only when `SLIC3R_SENTRY_DSN` is set (`CMakeLists.txt:55-69`) | — | MIT | Prusa-only |
| sol2 | 3.5.0, `deps/+Sol2/Sol2.cmake:3-4` | — | MIT | Prusa-only |
| spdlog | 1.15.3, `deps/+spdlog/spdlog.cmake:2-3` | — | MIT (`LICENSE:1`) | Prusa-only |
| Strawberry Perl (Windows build tool) | 5.40.5.1 portable, `deps/+OpenSSL/StrawberryPerl.cmake:14-15` | — | Perl Artistic/GPL (upstream; not re-read here) | Prusa-only |
| Tracy (profiler) | 0.13.1, `deps/+Tracy/Tracy.cmake:2-3`; instrumentation off by default (`CMakeLists.txt:33`) | — | BSD-3-Clause (`LICENSE:1-2`) | Prusa-only |
| trompeloeil (tests) | v49, `deps/+Trumpeloeil/Trumpeloeil.cmake:2-3` | — | BSL-1.0 | Prusa-only |
| yaml-cpp | 0.9.0, `deps/+yamlCpp/yamlCpp.cmake:2-3` | — | MIT | Prusa-only |
| yoga (layout) | 3.1.0 + patch, `deps/+yoga/yoga.cmake:2-3` | — | MIT (`LICENSE:1`) | Prusa-only |
| Z3 | 4.15.1, `deps/+z3/z3.cmake:2-3` | — | MIT (`LICENSE.txt:1-4`) | Prusa-only |
| zstd | 1.5.6, `deps/+zstd/zstd.cmake:2-3` | — | BSD-3-Clause or GPL-2.0, dual (`LICENSE:1`; upstream `COPYING` is GPLv2) | Prusa-only |
| libfyaml | `deps/-libfyaml` (the `-` prefix: not built) | — | not read | Prusa-only |
| Assimp | — | 5.4.3/5.3.1, `deps/Assimp/Assimp.cmake:1-7` ([B1](assimp-provenance-license-review.md)) | BSD-3-Clause + bundled zlib, MIT | Orca-only |
| libdatachannel | — | v0.24.5 Git tag, `deps/DataChannel/DataChannel.cmake:17-18` ([B2](libdatachannel-provenance-license-review.md)) | MPL-2.0 | Orca-only |
| Draco | — | 1.5.7, `deps/Draco/Draco.cmake:8` | Apache-2.0 | Orca-only |
| FFmpeg | — | n7.0.3 source, `deps/FFMPEG/FFMPEG.cmake:70`; Windows prebuilt `:14-33` ([B3](ffmpeg-source-build-license-review.md), [C1](ffmpeg-windows-prebuilt-review.md)) | LGPL-2.1+ source build; GPL-3.0 Windows prebuilt | Orca-only |
| GLFW | — (removed in 3.0.0-beta1, release notes "Others") | 3.4, `deps/GLFW/GLFW.cmake:15` | Zlib | Orca-only |
| libnoise | — | SoftFever fork 1.0, `deps/libnoise/libnoise.cmake:2` | LGPL-2.1 upstream; **unknown** at the fork tag (no license file at its root) | Orca-only |
| OpenCV | — | 4.14.0, `deps/OpenCV/OpenCV.cmake:29` | Apache-2.0 (4.5+) | Orca-only |
| CPython + Windows build inputs | — | 3.12.13, `deps/python3/python3.cmake:4-8` ([B5](cpython-pybind11-provenance-license-review.md), [C3](cpython-windows-build-inputs-review.md)) | PSF-2.0 | Orca-only |
| SolveSpaceLib | — | commit `4d870452`, `deps/SLVS/SLVS.cmake:6` (removed with the CAD tab, [0007](decisions/0007-remove-cad-tab.md)) | GPL-3.0 | Orca-only |
| wxInspector | — | v1.0.0, `deps/wxInspector/wxInspector.cmake:26` ([B6](wxinspector-provenance-license-review.md)) | **none** in the archive | Orca-only |
| uv (binary) | — | 0.11.21, root `CMakeLists.txt:128-141` ([C2](uv-binary-review.md)) | MIT/Apache-2.0 | Orca-only |

### 2.2 Bundled / vendored source

| Component | PrusaSlicer `bundled_deps/` (file:line) | OrcaSlicer `deps_src/` | License (evidence) | Status |
|---|---|---|---|---|
| admesh | `bundled_deps/CMakeLists.txt:3` | `deps_src/admesh` ([review](admesh-gpl-notice-review.md)) | GPL-2.0-or-later (`admesh/admesh/stl.h:6-8`) | shared |
| AGG | `:7` | `deps_src/agg` ([election](agg-2.4-provenance-license-election.md)) | AGG / Modified BSD dual (`agg/agg/copying:5`) | shared |
| ankerl::unordered_dense | `:38` | `deps_src/ankerl` | MIT (`ankerl/ankerl/unordered_dense.h:8`, SPDX) | shared |
| fast_float | `:25` | `deps_src/fast_float` (2.0.0) | MIT grant text (`fast_float/fast_float.h:17-19`) | shared |
| glu-libtess | `:6` | `deps_src/glu-libtess` | SGI Free Software License B 2.0 (`glu-libtess/src/tessmono.h:2`) | shared |
| hints (translation tool) | `:9` | `deps_src/hints` ([review](hints-utility-provenance.md)) | no notice; project code under the top-level AGPL | shared |
| Dear ImGui | **1.92.6** (`imgui/imgui/imgui.h:32`), GUI only (`:52-54`) | 1.83 (`deps_src/imgui/imgui/imgui.h`) | MIT (`imgui/LICENSE.txt`) | shared |
| libigl | `:8` | `deps_src/libigl` (v2.6.0, [review](mcut-libigl-license-review.md)) | MPL-2.0 (`libigl/igl/xml/write_triangle_mesh.h:5`) | shared |
| libnest2d | `:10` | `deps_src/libnest2d` | LGPL-3.0 (`libnest2d/LICENSE.txt:1`); a tool header says GPL (`tools/benchmark.h:4`) | shared |
| miniz | 2.1.0 (`miniz/miniz.h:1`), `:5` | `deps_src/miniz` 2.1.0 | public domain / Unlicense (`miniz/miniz.c:604`) | shared |
| QOI | `:19` | `deps_src/qoi` | MIT (`qoi/qoi.h:8`) | shared |
| semver | 0.2.0 (`semver/semver.h:16`), `:13` | `deps_src/semver` | MIT (`semver/semver.h:5`) | shared |
| stb_dxt | `:41` | `deps_src/stb_dxt` ([review](stb-dxt-provenance-review.md)) | BSD-2-Clause (`stb_dxt/stb_dxt.h:6`) | shared |
| Clipper (legacy) | **6.2.6** (`clipper/include/clipper/clipper.hpp:44`), `:11`; Clipper2 is compiled out (`src/libslic3r/src/libslic3r/ClipperUtils.hpp:4`) | removed in 2.5.0 | BSL-1.0 (`clipper.hpp:10`) | Prusa-only |
| AVRDUDE | present, **not built** (`:4` commented: "FirmwareUpdater is not ported yet") | — | GPL-2.0 (`avrdude/avrdude/COPYING`) | Prusa-only |
| Int128 | `:28` | — | BSL-1.0 (`int128/Int128.hpp:16`) | Prusa-only |
| localesutils | `:31` | — | no notice; Prusa code | Prusa-only |
| slic3r-domain-types | `:1` | — | no notice; Prusa code | Prusa-only |
| stb_image / stb_image_write / stb_image_resize2 | `:44` | — | public domain or MIT (`stb_image/stb_image_write.h:1`, `stb_image_resize2.h:1`) | Prusa-only |
| WebView2 headers | `:47-50` | (Orca keeps them under `deps/WebView2`) | Microsoft SDK terms; no notice | Prusa-only |
| Clipper2 | — | `deps_src/clipper2` 2.0.1 ([inventory §0.2](vendored-source-and-patch-inventory.md)) | BSL-1.0 | Orca-only |
| earcut | — | `deps_src/earcut` ([review](earcut-provenance-review.md)) | ISC | Orca-only |
| Expat (stripped 2.2.0) | — | `deps_src/expat` | MIT | Orca-only |
| ImGuizmo | — (a modified ImGuizmo file lives in `src/slic3r-shared/include/Slic3r/App/Imgui/NavigationCube.hpp:2`) | `deps_src/imguizmo` | MIT | Orca-only |
| MCUT | — | `deps_src/mcut` ([review](mcut-libigl-license-review.md)) | GPL-3.0-or-later | Orca-only |
| md4c | — | `deps_src/md4c` ([review](md4c-provenance-license-review.md)) | MIT | Orca-only |
| mdns | — | `deps_src/mdns` ([review](mdns-provenance-license-review.md); removal [0004](decisions/0004-remove-creality-lan-discovery.md)) | public domain + AGPL-3.0 wrapper | Orca-only |
| minilzo | — | `deps_src/minilzo` | GPL-2.0-or-later | Orca-only |
| pybind11 | — | `deps_src/pybind11` 3.0.1 ([B5](cpython-pybind11-provenance-license-review.md)) | BSD-3-Clause | Orca-only |
| Shiny | — | `deps_src/Shiny` | MIT | Orca-only |

Not counted above: Prusa's `bundled_deps/CMakeLists.txt` adds no other directory; both trees also hold first-party libraries under `src/` (Prusa: `libseqarrange`, `libvgcode`, `libpgcode`, `occt_wrapper` and 23 `slic3r-*` libraries).

## 3. License picture at the tag (AC2)

### 3.1 Top-level and other licenses

- `LICENSE` at the Prusa tag is the GNU AGPL v3 text (`LICENSE:1-2`), the same as OrcaSlicer. Changing base does not change what the project can ship under ([goals Q16](goals.md#6-licensing-objective)).
- The 3.0.0-alpha11 release notes say the rewritten GUI stays open source "although … it would have been technically possible to separate it from the slicing backend and close its source code" ([alpha11 notes](https://github.com/prusa3d/PrusaSlicer/releases/tag/version_3.0.0-alpha11)). That is a statement of intent, not a license term.
- Components under other licenses are in the "License" column of §2. Licenses that do not occur in the Orca baseline: **EPL-2.0/EDL-1.0** (Paho), **CC0-1.0** (tl-expected), **LGPL-2.1** libdwarf, **dual BSD/GPL-2.0** zstd, **ISC** heatshrink.
- The Windows release zip (`PrusaSlicer-3.0.0-beta1.zip`, SHA-256 `bb47bde9…7c69`, matches the GitHub asset digest) contains **no license or notice file**. 3.0.0-beta1 says the About dialog lists the third-party libraries ([beta1 notes](https://github.com/prusa3d/PrusaSlicer/releases/tag/version_3.0.0-beta1), "Other improvements").
- The zip ships `crashpad_handler.exe` (SHA-256 `f3aa719e…a94a`), so the official build has crash reporting compiled in. In source, it is enabled only when the `SLIC3R_SENTRY_DSN` build variable is set (`CMakeLists.txt:55-69`, `src/slic3r-app-launcher/src/Slic3r/App/Launcher/SentryScope.cpp:64`). A project build would leave it empty.

### 3.2 Open blockers from the Orca review

| Blocker (Orca 2.5.0) | PrusaSlicer 3.0.0-beta1 | Evidence |
|---|---|---|
| **OCCT `TKGeomBase`: eight files with a "commercial software by OPEN CASCADE SAS … may not be provided … to any third party" header** ([#62](https://github.com/dvystrcil/quality-first-slicer/issues/62), [OCCT check §3](occt-8.0.1-license-file-check.md#3-source-file-headers)) | **does not apply** | Pin `V7_6_1.zip`, SHA-256 `b7cf6543…d1b3` (`deps/+OCCT/OCCT.cmake:5-6`); re-downloaded and the hash matched. Of its 35,508 files, none is named `GeomConvert_CurveToAnaCurve`, `GeomConvert_SurfToAnaSurf`, `Geom2dConvert_ApproxArcsSegments`, `Geom2dConvert_PPoint` or `ShapeAnalysis_CanonicalRecognition` (GitHub contents API at `V7_6_1` agrees, while a control file `src/GeomConvert/GeomConvert.cxx` exists). A search of every file for the two header phrases finds **one** file: `samples/qt/AndroidQt/res/qml/main.qml`. Prusa does not build or install samples (`OCCT.cmake:41-48`: `BUILD_SAMPLES_QT=OFF`, `INSTALL_SAMPLES=OFF`); the file is still inside the source archive. The comment at `OCCT.cmake:2-4` says Prusa stays on 7.6.1 because newer versions triangulate chamfers wrongly (SPE-2257, "still not fixed" in 7.9.3) |
| CGAL packages under GPL-3.0+ ([CGAL 6.2.1 review §6](cgal-6.2.1-package-license-review.md#6-open-questions)) | **applies** | CGAL 5.6.2 (`deps/+CGAL/CGAL.cmake:3-4`); Prusa has a `slic3r-biz-cgal-algorithms` library. The package closure was not computed, so this is the same open question on a different version |
| FFmpeg: GPL-3.0 Windows prebuilt vs LGPL source build, no corresponding source ([C1](ffmpeg-windows-prebuilt-review.md), [B3](ffmpeg-source-build-license-review.md)) | **does not apply** | No `deps/+FFMPEG`; no `avcodec`/`libav`/`ffmpeg` match in `src/`, `cmake/` or `CMakeLists.txt` |
| GMP/MPFR: Windows x64 uses prebuilt GMP **5.0.1** / MPFR **3.0.0** DLLs, not the 6.x/4.x sources ([Windows binary provenance](windows-binary-provenance.md)) | **applies, identically** | `deps/+GMP/gmp/lib/win64/libgmp-10.dll` SHA-256 `fec43cb1…3013f009` and `deps/+MPFR/mpfr/lib/win64/libmpfr-4.dll` `09b3b868…391ed927` are byte-identical to Orca's `deps/GMP/gmp/lib/win-x64/libgmp-10.dll` and `deps/MPFR/mpfr/lib/win-x64/libmpfr-4.dll` (re-hashed at `5219af87`), which the Orca review records. The DLLs in the release zip differ in bytes (`libgmp-10.dll` `1aca2f0e…dcab`) because they carry a DigiCert code signature from Prusa Research, but their version resources still say GMP 5.0.1.0 and MPFR 3.0.0.0 |

### 3.3 New items Prusa 3.0 would bring

1. **`matdb`**: a material database downloaded at deps-build time from `slicer-assets.prusa3d.com` with no hash and no version (`deps/+matdb/matdb.cmake:7`). The file served on 2026-12-19 (SHA-256 `fa50dabd…33e9be`, `Last-Modified: Sat, 19 Dec 2026 01:00:38 GMT`) is newer than the tag, so a build of the tag is not reproducible. The archive has no license file. Under AGENTS.md §6 this is unreviewable as is.
2. **EPL-2.0 (Paho MQTT)** next to AGPL-3.0: compatibility depends on EPL-2.0's "Secondary License" clause and on how the files are designated. Open question, not answered here.
3. **Online features**: Prusa Account, Prusa Connect (cloud or self-hosted since alpha15), Printables, a Lua plugin system and an online plugin marketplace (alpha13). alpha11 says all online services can be disabled in the first-run wizard, before any network contact.

## 4. Goals G1–G6 (AC3)

Each goal is scored for this project's use, from the evidence below. "+" favours that base, "0" no clear difference, "−" works against it.

### 4.1 G1: Trustworthy defaults

| | OrcaSlicer 2.5.0 | PrusaSlicer 3.0.0-beta1 |
|---|---|---|
| Arc fitting | `enable_arc_fitting` (`src/libslic3r/PrintConfig.cpp:4426`); turning it off for Klipper is milestone M4 | `arc_fitting` defaults to `disabled` (`src/slic3r-domain/src/Slic3r/Domain/ConfigDefsFDM.cpp:70-83`) |
| Filament-level overrides | Fixed key list: retraction, z-hop, wipe (`src/libslic3r/Preset.cpp:1542-1554`; `m_filament_retract_keys`, `PrintConfig.cpp:9087`). `dont_slow_down_outer_wall` (`PrintConfig.cpp:3035`) and `slow_down_for_layer_cooling` (`:2304`) are filament options; `outer_wall_speed` (`:2702`) is process-only | General model: each key declares the boxes that may override it (`ConfigDef.hpp:91`, `overrides_in`). Filament may override 19 keys: `bridge_flow_ratio` (`ConfigDefsFDM.cpp:352-354`), `internal_bridge_flow_ratio` (`:369-371`), the retraction/lift/travel family `retract_before_travel` … `deretract_speed` (`:3313-3516`), `seam_gap_distance` (`:3528-3530`), `wipe` (`:4834-4836`). Filament-located speed caps: `filament_max_volumetric_speed` (`:1204-1209`), `filament_infill_max_speed` (`:1217-1221`), `filament_infill_max_crossing_speed` (`:1232-1236`), in option group `Filament_Overrides_PrintSpeedOverride` |
| Outer-wall speed per filament (#65) | No | **No**: `external_perimeter_speed` may be overridden in Tool, Object, Volume and macro slots only (`ConfigDefsFDM.cpp:977-979`); same for `perimeter_speed` (`:3099-3101`); `external_perimeter_acceleration` in Tool and macro (`:3055-3057`) |
| Cooling slowdown shape | All-or-nothing `dont_slow_down_outer_wall` | `cooling_slowdown_logic` (filament): `uniform_cooling` (default) or `consistent_surface`, which keeps the first two perimeters at speed until other features cannot absorb the slowdown; plus `cooling_perimeter_transition_distance` (filament). Code: `src/libslic3r/src/libslic3r/GCode/CoolingBuffer.cpp:157-167`, `:956-962`, `:1081-1084` |
| Score | 0 | + (better model to learn from; the specific #65 key is still missing) |

The legacy `src/slic3r-shared/src/Slic3r/Biz/Config/Legacy/PrintConfig.cpp` still exists (filament keys at `:1263-1596`), but the effective definitions and override locations are in `ConfigDefsFDM.cpp`. The 3.0 model is a working example of option B in #65 (a general override chain with printer → tool → filament → object → volume); as AGPL code it could be studied, but no code is copied by this document.

### 4.2 G2: Accurate G-code

PrusaSlicer is the G2 reference itself, so on a Prusa base G2 would mean "do not regress your own base"; the corpus in M2 would still be needed. On the cube (§6) both slicers produce the same feature structure and close totals; neither run measures accuracy. Score: Orca 0, Prusa + (by definition of the benchmark), unmeasured.

### 4.3 G3: User-owned profiles

| | OrcaSlicer 2.5.0 | PrusaSlicer 3.0.0-beta1 |
|---|---|---|
| Format | JSON vendor bundles, `resources/profiles/*.json` (73 vendor files); `inherits` chains | YAML presets with conditional branching on hardware "features", `resources/presets/**/*.yaml` (545 files); alpha13 notes: "preset evaluation errors now show the location in the YAML file" |
| Bundled printers | 73 vendors, including Elegoo, Voron, Prusa and Bambu (`resources/profiles/BBL`, 2,516 files) | **Prusa only**: `resources/presets/prusa-research-fff`, `prusa-research-sla`. `https://preset-repo-api.prusa3d.com/v2/repos` lists one repository, "Prusa FFF" (fetched 2026-12-19). Elegoo appears only as filament presets |
| Sync | Orca Cloud through `OrcaCloudServiceAgent` (`src/slic3r/CMakeLists.txt:800-801`), goals Q13 | Prusa Connect, cloud or self-hosted (alpha15); "Printer synchronization" for Connect printers (beta1). No user-chosen folder/git/WebDAV backend found |
| Offline | Network features optional per Q12–Q14 work | First-run wizard can disable every online service before any network contact (alpha11 "Offline mode") |
| Score | 0 | + for format and offline mode, − for vendor coverage |

### 4.4 Klipper / Kalico and Bambu

- Both have a Klipper G-code flavor: Orca `"klipper"` (`src/libslic3r/PrintConfig.cpp:226`, `:4643`); Prusa `gcfKlipper` (`ConfigDefsFDM.cpp:2112`). Kalico is a Klipper fork and uses the Klipper flavor in both; neither has a separate Kalico entry.
- Bambu: Orca has the profiles and the network-plugin loader (Q12). Prusa has neither; `git grep -i 'Bambu\|BBL' src` gives 74 hits, not checked one by one. Bambu compatibility is in scope in the [product vision](product-vision.md), so a Prusa base would need the Bambu profile set ported or rebuilt.

### 4.5 G4: Lean, and G5: UI

- **G4.** Prusa 3.0 is larger in dependencies (§2: 54 + 20 directories against 32 + 27) and adds a Lua runtime, an MQTT stack, an SMT solver (Z3), SDL, a layout engine (yoga) and crash reporting. It drops FFmpeg, CPython, OpenCV, Assimp, libdatachannel and Draco, which are Orca's heaviest recent additions. Source size: Prusa `src/` holds 3,486 files and 719,212 lines of C/C++; Orca `src/` holds 1,666 files and 903,781 lines (`git ls-files … | xargs cat | wc -l`, not a SLOC count). Score: Orca 0, Prusa −.
- **G5.** 3.0 is a from-scratch UI: new left sidebar, multiple beds with different configs, multiple projects, an "Edit extruders" mode, native Wayland (alpha11, beta1 notes). G5 as written says "keep OrcaSlicer's workflow, with progressive disclosure", and Q5 (which UI problems matter) is still open. Nothing was run in the GUI for this document. Score: Orca + against G5 as written; Prusa unknown.

### 4.6 G6: Honest validation, and the MCP server

- **G6.** Neither base labels profiles with an evidence level. Prusa's tree has 489 test files under `src/*/test/` plus 148 under `tests/`; Orca has 614 under `tests/`. Score: 0 / 0.
- **MCP server.** Prusa: `src/slic3r-biz-mcp` (server, tools, Streamable HTTP transport, 8 test files). It listens on `127.0.0.1` only (`src/slic3r-biz-mcp/src/Slic3r/Biz/Mcp/StreamableHttpTransport.cpp:107`, `:206`), rejects other `Host` names (`HttpRequestValidation.cpp:23`), and per the beta1 notes is off by default with an API key. Orca 2.5.0 has an MCP control socket only for the Design/CAD tab (`src/slic3r/CMakeLists.txt:858`), which [0007](decisions/0007-remove-cad-tab.md) removes.

### 4.7 Scorecard

| Goal | OrcaSlicer 2.5.0 | PrusaSlicer 3.0.0-beta1 |
|---|---|---|
| G1 defaults / overrides | 0 | + |
| G2 G-code accuracy | 0 | + (it is the benchmark) |
| G3 profiles | 0 | + format/offline, − vendors |
| G4 lean | 0 | − |
| G5 UI (as written) | + | unknown |
| G6 validation | 0 | 0 |
| Release blocker #62 | **blocked** | **clear** |
| Maturity | stable release | beta; alpha11 says not feature-complete versus 2.9.6 |

## 5. Rebase cost (context for §7)

Every audit in `docs/` is pinned to Orca. A Prusa base would restart provenance work for the 39 Prusa-only rows in §2 and re-review the shared ones at new versions (§2). The 3.0 tree is a re-architecture (alpha11 "Internal architecture refactoring"; 23 `src/slic3r-*` libraries), so Orca patches do not carry over either. 3.0 is a beta; the configuration directory is `PrusaSlicer3-dev` for betas (beta1 notes).

## 6. Matched cube slice (AC4)

> **Re-check ([#81](https://github.com/dvystrcil/quality-first-slicer/issues/81)).** This slice used `prusa_args.txt` before the [mirror audit](slicing-speed-study.md#prusa-mirror-audit). That version differed from the Orca preset in 32 options, among them avoid crossing walls, Arachne walls, the skirt and retraction. The results below predate the fix and have not been rerun: the timing study's rerun used PrusaSlicer 2.9.8, not the 3.0 beta measured here. Until a rerun, treat the Prusa U and C numbers as unconfirmed.

**Evidence level: automated** (G-code read by a script). No printer was used.

### 6.1 Setup

| | OrcaSlicer | PrusaSlicer |
|---|---|---|
| Binary | **OrcaSlicer 2.5.0** Flathub build (G-code header "generated by OrcaSlicer 2.5.0"), image `gpu-batch-orcaslicer:lay2` (`sha256:0966a63f…`, from `gpu-batch-docker` with `ORCASLICER_VERSION=2.5.0`, Flathub commit `e6c923c1…`). This is upstream 2.5.0, not a fork build | **PrusaSlicer 3.0.0-beta1** official Windows zip (SHA-256 `bb47bde9…7c69`), run under Wine 10.0 (`wine 10.0~repack-12ubuntu1`, Ubuntu 26.04.1) in [`tools/base-comparison-slice/Dockerfile.wine`](../tools/base-comparison-slice/Dockerfile.wine). No Linux build of the beta exists (release assets: `.dmg`, `.zip`; Flathub stable and beta are 2.9.8) |
| Model | Voron Design Cube v7: Orca's `handy_models/Voron_Design_Cube_v7.drc` exported with `orca-slicer --export-stl` (3,414 triangles, 30 × 30 × 30 mm, SHA-256 `3b7d0aaa…9415`). Both slicers read the same STL | same |
| Profiles | The owner's Neptune 4 Pro presets from `dvystrcil/gpu-batch-docker` `213c932`, `tests/compose/fixtures/orca/` (machine, process, filament "E RPETG Red"): 0.4 mm nozzle, 0.2 mm layers, 3 walls, outer wall 200 mm/s, accel 15150, Klipper flavor, PETG, `slow_down_layer_time` 8 s, `slow_down_min_speed` 10, fan 0–30 % below 20 s | The effective Orca values, mirrored as CLI options in [`prusa_args.txt`](../tools/base-comparison-slice/prusa_args.txt): same widths, speeds, accelerations, shells, gyroid 15 %, volumetric cap 32 mm³/s, `slowdown_below_layer_time` 8, `min_print_speed` 10, `fan_below_layer_time` 20. The G-code confirms `nozzle_diameter = 0.4`, `gcode_flavor = klipper`, `layer_height = 0.2`, `perimeters = 3` |
| Variants | **A**: `dont_slow_down_outer_wall = 0` (fixture as is). **B**: `= 1` | **U**: `cooling_slowdown_logic = uniform_cooling` (the default). **C**: `consistent_surface` |

Known mismatches: Orca ramps speed over the first four layers (`slow_down_layers = 4`, no Prusa equivalent); Orca prints walls inner-outer-inner (`wall_sequence`), Prusa inner-to-outer; overhang slowdowns use each slicer's own logic (Orca `enable_overhang_speed = 1`, Prusa `enable_dynamic_overhang_speeds = 1`). Overhang walls are separate features (`Overhang wall` / `Overhang perimeter`) and are not in the outer-wall numbers. Both print one object and 150 layers with the same Z values.

### 6.2 Commands

```sh
# Wine image (once)
docker build -t qfs-wine:local -f tools/base-comparison-slice/Dockerfile.wine tools/base-comparison-slice
# Work dir W holds: in/voron_cube.stl, fx/orca/{machine,process,filament}/*.json (the fixtures),
# fx/fil_slow.json (fixture filament), fx/fil_dontslow.json (same with "dont_slow_down_outer_wall": ["1"]),
# and the three files from tools/base-comparison-slice/.
docker run --rm -u "$(id -u):$(id -g)" -e LC_NUMERIC=C -e HOME=/tmp -v "$W":/w --entrypoint sh \
  gpu-batch-orcaslicer:lay2 /w/orca_run.sh slow /w/fx/fil_slow.json
docker run --rm -u "$(id -u):$(id -g)" -e LC_NUMERIC=C -e HOME=/tmp -v "$W":/w --entrypoint sh \
  gpu-batch-orcaslicer:lay2 /w/orca_run.sh dontslow /w/fx/fil_dontslow.json
# PrusaSlicer: P is the unzipped PrusaSlicer-3.0.0-beta1.zip
docker run --rm -e HOME=/tmp/h -e WINEPREFIX=/tmp/h/.wine -v "$P":/ps:ro -v "$W":/w qfs-wine:local \
  sh /w/prusa_run.sh uniform uniform_cooling
docker run --rm -e HOME=/tmp/h -e WINEPREFIX=/tmp/h/.wine -v "$P":/ps:ro -v "$W":/w qfs-wine:local \
  sh /w/prusa_run.sh consistent consistent_surface
# Per-layer outer-wall feed rates
python3 tools/gcode-feature-feedrates.py "$W"/out/orca-slow/plate_1.gcode --feature "Outer wall" --json
python3 tools/gcode-feature-feedrates.py "$W"/out/prusa-uniform/cube.gcode --feature "External perimeter" --json
```

[`tools/gcode-feature-feedrates.py`](../tools/gcode-feature-feedrates.py) (tests: [`tests/test_gcode_feature_feedrates.py`](../tests/test_gcode_feature_feedrates.py)) reads the commanded `F` of every extruding move of the named `;TYPE:` feature, per `;LAYER_CHANGE`. It does not model acceleration. Per-layer results for all four runs: [`audit/base-comparison-prusaslicer-3.0/`](../audit/base-comparison-prusaslicer-3.0/).

| Output | SHA-256 |
|---|---|
| Orca A `plate_1.gcode` | `8040bc10deb511a942a3c1cc3db475c80666ecc4e21552c1e2d9c6a1f512e50d` |
| Orca B `plate_1.gcode` | `e97516980be53a6d7cac401f3de14cae187281ea24f2e139505cb088fa84cda3` |
| Prusa U `cube.gcode` | `b40f171c352a3923178ce055962b79bb73ab60b4cf8119ec8377e9e73265008f` |
| Prusa C `cube.gcode` | `59d6ad8c6d62ec2b00247106f206e0f6dd9510991f27dc93f057052130ab6b0c` |

**Determinism:** a second Prusa U run from the committed kit gave a different hash. Apart from `M73` progress lines, the only difference is path order on layers 72–73; their mean outer-wall speed differs by at most 0.2 mm/s, and the estimated time is the same. Orca was not re-run.

### 6.3 Results

Totals are each slicer's own "estimated printing time (normal mode)" from the G-code. Layer statistics cover layers 5–145, which leaves out Orca's first-layer ramp and the top layers that are slow enough without slowdown.

| Run | Estimated time | Mean of per-layer means (mm/s) | Lowest / highest layer mean | Std. dev. | Layers ≥ 180 mm/s | Layers ≤ 130 mm/s |
|---|---|---:|---:|---:|---:|---:|
| Orca A (slowdown applies to outer wall) | 25 min 27 s | 110.0 | 87.9 / 186.7 | 16.0 | 1 | 136 |
| Orca B (`dont_slow_down_outer_wall`) | 25 min 35 s | 191.2 | 148.8 / 200.0 | 8.2 | 135 | 0 |
| Prusa U (`uniform_cooling`) | 24 min 59 s | 117.4 | 94.6 / 184.4 | 16.8 | 1 | 114 |
| Prusa C (`consistent_surface`) | 25 min 37 s | 180.8 | 135.7 / 200.0 | 11.9 | 70 | 0 |

What the numbers show:

- **The #65 band case reproduces in both A and U.** Most layers sit near 8 s, so their outer wall is slowed to 90–130 mm/s. Layers that are slow for other reasons run at the full 200 mm/s: layer 74 (Z 14.8, the bridge over the cut-outs) at 186.7 (A) and 166.7 (U), the top layers 146–150 at 200, and Prusa layer 121 at 184.4. Those jumps are the bands the owner photographed.
- **B and C remove the slowdown from the wall,** and other features absorb it: the naive layer time stays at about 7.9 s (Orca B) and 7.2–7.8 s (Prusa C), so cooling time is kept. Prusa C is less complete than Orca B: on layers where infill cannot absorb all of it (for example layers 7–11 and 46–60), it still slows the wall to 135–180 mm/s.
- **Neither base gives the owner's target** of "outer wall at about 110–120 mm/s on every layer" from the filament alone. On Orca it is a process change; on Prusa 3.0 it is a print or tool-print change, because `external_perimeter_speed` cannot be overridden by a filament (§4.1).

<details><summary>Per-layer mean outer-wall feed rate, mm/s (all 150 layers)</summary>

A = Orca, slowdown on wall; B = Orca, `dont_slow_down_outer_wall`; U = Prusa `uniform_cooling`; C = Prusa `consistent_surface`. Min, max, move count and naive layer time per layer are in the JSON files.

| Layer | Z (mm) | Orca A | Orca B | Prusa U | Prusa C |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.2 | 150.0 | 150.0 | 150.0 | 150.0 |
| 2 | 0.4 | 134.3 | 134.3 | 105.0 | 105.0 |
| 3 | 0.6 | 168.8 | 168.8 | 161.2 | 161.2 |
| 4 | 0.8 | 178.7 | 178.7 | 176.2 | 176.2 |
| 5 | 1.0 | 91.3 | 188.8 | 97.4 | 177.0 |
| 6 | 1.2 | 99.2 | 189.1 | 97.2 | 177.8 |
| 7 | 1.4 | 92.2 | 169.6 | 115.2 | 144.4 |
| 8 | 1.6 | 91.4 | 148.8 | 94.6 | 135.7 |
| 9 | 1.8 | 91.0 | 150.0 | 94.8 | 137.3 |
| 10 | 2.0 | 90.3 | 151.3 | 98.1 | 138.9 |
| 11 | 2.2 | 90.0 | 154.8 | 95.3 | 141.7 |
| 12 | 2.4 | 97.5 | 190.7 | 100.2 | 159.9 |
| 13 | 2.6 | 102.8 | 190.8 | 106.1 | 180.4 |
| 14 | 2.8 | 95.6 | 191.8 | 97.6 | 183.1 |
| 15 | 3.0 | 96.1 | 191.9 | 100.0 | 183.3 |
| 16 | 3.2 | 107.4 | 191.9 | 99.9 | 183.4 |
| 17 | 3.4 | 97.0 | 192.0 | 116.1 | 183.5 |
| 18 | 3.6 | 97.8 | 192.2 | 108.4 | 184.1 |
| 19 | 3.8 | 101.8 | 192.4 | 107.5 | 184.4 |
| 20 | 4.0 | 101.0 | 192.5 | 108.2 | 184.9 |
| 21 | 4.2 | 105.3 | 193.4 | 111.4 | 185.6 |
| 22 | 4.4 | 103.7 | 193.5 | 110.1 | 185.4 |
| 23 | 4.6 | 101.2 | 194.0 | 106.3 | 186.5 |
| 24 | 4.8 | 100.5 | 194.3 | 104.9 | 187.1 |
| 25 | 5.0 | 100.2 | 194.7 | 105.2 | 187.4 |
| 26 | 5.2 | 99.9 | 196.9 | 105.8 | 190.6 |
| 27 | 5.4 | 100.6 | 197.2 | 106.7 | 190.3 |
| 28 | 5.6 | 100.6 | 197.1 | 106.7 | 191.5 |
| 29 | 5.8 | 101.2 | 197.3 | 109.1 | 190.0 |
| 30 | 6.0 | 104.0 | 197.5 | 111.5 | 191.4 |
| 31 | 6.2 | 103.7 | 197.9 | 111.9 | 193.7 |
| 32 | 6.4 | 103.4 | 197.5 | 110.0 | 195.0 |
| 33 | 6.6 | 102.7 | 197.3 | 112.3 | 193.7 |
| 34 | 6.8 | 101.0 | 197.2 | 109.6 | 193.5 |
| 35 | 7.0 | 100.2 | 197.0 | 107.8 | 193.2 |
| 36 | 7.2 | 100.5 | 197.0 | 108.7 | 193.0 |
| 37 | 7.4 | 101.5 | 197.1 | 107.3 | 192.7 |
| 38 | 7.6 | 102.6 | 197.1 | 109.6 | 192.3 |
| 39 | 7.8 | 104.8 | 197.1 | 112.5 | 192.0 |
| 40 | 8.0 | 128.4 | 191.4 | 170.1 | 185.6 |
| 41 | 8.2 | 105.3 | 200.0 | 108.9 | 200.0 |
| 42 | 8.4 | 112.2 | 196.9 | 131.1 | 192.7 |
| 43 | 8.6 | 108.9 | 193.8 | 124.4 | 188.9 |
| 44 | 8.8 | 116.6 | 190.9 | 130.9 | 185.8 |
| 45 | 9.0 | 120.6 | 188.1 | 131.6 | 183.8 |
| 46 | 9.2 | 119.3 | 184.1 | 125.3 | 173.9 |
| 47 | 9.4 | 122.7 | 196.3 | 125.4 | 172.5 |
| 48 | 9.6 | 126.2 | 196.0 | 133.7 | 173.1 |
| 49 | 9.8 | 126.8 | 195.7 | 128.3 | 174.0 |
| 50 | 10.0 | 127.8 | 195.4 | 126.1 | 175.8 |
| 51 | 10.2 | 126.8 | 195.1 | 127.3 | 176.9 |
| 52 | 10.4 | 128.6 | 194.8 | 130.2 | 178.0 |
| 53 | 10.6 | 123.9 | 194.5 | 126.9 | 178.8 |
| 54 | 10.8 | 123.0 | 194.2 | 132.2 | 178.9 |
| 55 | 11.0 | 121.6 | 194.0 | 124.2 | 179.0 |
| 56 | 11.2 | 124.8 | 193.7 | 121.5 | 179.4 |
| 57 | 11.4 | 128.5 | 193.5 | 125.8 | 179.0 |
| 58 | 11.6 | 127.5 | 193.3 | 124.9 | 178.5 |
| 59 | 11.8 | 123.5 | 193.1 | 117.7 | 177.1 |
| 60 | 12.0 | 116.3 | 192.6 | 122.3 | 173.4 |
| 61 | 12.2 | 118.2 | 191.2 | 121.1 | 173.6 |
| 62 | 12.4 | 117.2 | 191.3 | 121.4 | 174.3 |
| 63 | 12.6 | 117.0 | 191.2 | 126.4 | 174.1 |
| 64 | 12.8 | 117.3 | 191.4 | 122.6 | 173.8 |
| 65 | 13.0 | 117.4 | 191.5 | 126.0 | 174.2 |
| 66 | 13.2 | 118.9 | 191.6 | 125.3 | 174.2 |
| 67 | 13.4 | 117.8 | 191.8 | 120.1 | 174.8 |
| 68 | 13.6 | 116.4 | 191.9 | 119.5 | 175.0 |
| 69 | 13.8 | 116.4 | 192.0 | 119.8 | 175.6 |
| 70 | 14.0 | 115.9 | 192.1 | 117.9 | 174.8 |
| 71 | 14.2 | 112.4 | 192.2 | 117.5 | 175.8 |
| 72 | 14.4 | 115.7 | 187.0 | 118.2 | 169.1 |
| 73 | 14.6 | 117.7 | 190.2 | 132.4 | 171.1 |
| 74 | 14.8 | 186.7 | 186.7 | 166.7 | 166.7 |
| 75 | 15.0 | 155.0 | 188.6 | 169.8 | 169.8 |
| 76 | 15.2 | 155.8 | 185.4 | 161.2 | 170.1 |
| 77 | 15.4 | 162.5 | 193.7 | 157.8 | 170.1 |
| 78 | 15.6 | 118.2 | 193.3 | 121.1 | 170.0 |
| 79 | 15.8 | 117.7 | 193.2 | 118.0 | 170.5 |
| 80 | 16.0 | 116.2 | 193.2 | 118.0 | 172.3 |
| 81 | 16.2 | 115.9 | 193.5 | 117.8 | 174.4 |
| 82 | 16.4 | 117.0 | 193.3 | 121.5 | 175.4 |
| 83 | 16.6 | 120.5 | 193.2 | 123.2 | 176.0 |
| 84 | 16.8 | 115.5 | 193.1 | 117.9 | 176.3 |
| 85 | 17.0 | 115.3 | 193.0 | 115.7 | 176.4 |
| 86 | 17.2 | 113.4 | 193.0 | 114.9 | 176.4 |
| 87 | 17.4 | 115.2 | 192.8 | 113.8 | 176.6 |
| 88 | 17.6 | 114.5 | 192.7 | 111.2 | 176.3 |
| 89 | 17.8 | 115.8 | 192.6 | 113.0 | 175.3 |
| 90 | 18.0 | 116.2 | 191.0 | 114.7 | 171.4 |
| 91 | 18.2 | 126.6 | 185.2 | 129.8 | 167.7 |
| 92 | 18.4 | 123.0 | 190.8 | 140.8 | 173.5 |
| 93 | 18.6 | 123.5 | 191.0 | 133.8 | 174.3 |
| 94 | 18.8 | 122.8 | 191.2 | 135.9 | 175.8 |
| 95 | 19.0 | 122.1 | 191.4 | 140.5 | 175.9 |
| 96 | 19.2 | 123.1 | 191.6 | 136.7 | 176.8 |
| 97 | 19.4 | 123.9 | 191.8 | 136.8 | 177.1 |
| 98 | 19.6 | 124.5 | 192.1 | 135.2 | 177.6 |
| 99 | 19.8 | 122.4 | 192.3 | 136.0 | 177.9 |
| 100 | 20.0 | 121.5 | 192.5 | 138.2 | 178.2 |
| 101 | 20.2 | 121.3 | 192.8 | 131.8 | 179.8 |
| 102 | 20.4 | 118.8 | 193.1 | 130.1 | 180.2 |
| 103 | 20.6 | 116.9 | 193.4 | 126.1 | 181.0 |
| 104 | 20.8 | 115.7 | 192.1 | 122.4 | 176.2 |
| 105 | 21.0 | 113.8 | 182.5 | 120.0 | 169.8 |
| 106 | 21.2 | 109.0 | 177.4 | 110.8 | 176.9 |
| 107 | 21.4 | 106.5 | 186.9 | 110.3 | 176.9 |
| 108 | 21.6 | 98.9 | 187.0 | 101.6 | 177.0 |
| 109 | 21.8 | 99.4 | 187.1 | 102.9 | 176.9 |
| 110 | 22.0 | 93.9 | 187.2 | 99.3 | 176.2 |
| 111 | 22.2 | 91.9 | 188.0 | 97.0 | 184.9 |
| 112 | 22.4 | 91.8 | 188.0 | 97.8 | 184.8 |
| 113 | 22.6 | 91.7 | 188.0 | 98.8 | 184.9 |
| 114 | 22.8 | 92.0 | 188.0 | 99.2 | 184.9 |
| 115 | 23.0 | 92.4 | 188.0 | 99.6 | 185.1 |
| 116 | 23.2 | 93.0 | 188.0 | 100.0 | 185.2 |
| 117 | 23.4 | 94.4 | 188.0 | 105.2 | 185.0 |
| 118 | 23.6 | 102.0 | 188.0 | 110.0 | 185.0 |
| 119 | 23.8 | 103.8 | 188.0 | 109.4 | 184.8 |
| 120 | 24.0 | 155.2 | 188.0 | 118.9 | 184.6 |
| 121 | 24.2 | 119.7 | 188.0 | 184.4 | 184.4 |
| 122 | 24.4 | 120.0 | 188.0 | 151.4 | 183.8 |
| 123 | 24.6 | 118.8 | 187.9 | 155.2 | 183.1 |
| 124 | 24.8 | 124.4 | 187.9 | 148.5 | 182.5 |
| 125 | 25.0 | 95.4 | 188.5 | 112.5 | 183.0 |
| 126 | 25.2 | 97.1 | 188.5 | 113.0 | 183.9 |
| 127 | 25.4 | 96.0 | 188.5 | 108.9 | 183.6 |
| 128 | 25.6 | 93.8 | 188.4 | 107.2 | 183.6 |
| 129 | 25.8 | 93.2 | 188.4 | 106.9 | 184.2 |
| 130 | 26.0 | 93.6 | 188.4 | 108.0 | 185.3 |
| 131 | 26.2 | 93.4 | 188.3 | 106.5 | 186.5 |
| 132 | 26.4 | 102.4 | 194.0 | 106.8 | 200.0 |
| 133 | 26.6 | 92.4 | 200.0 | 99.6 | 200.0 |
| 134 | 26.8 | 92.2 | 200.0 | 99.4 | 200.0 |
| 135 | 27.0 | 91.5 | 200.0 | 96.1 | 200.0 |
| 136 | 27.2 | 93.1 | 200.0 | 96.5 | 200.0 |
| 137 | 27.4 | 90.7 | 200.0 | 104.4 | 200.0 |
| 138 | 27.6 | 91.7 | 200.0 | 101.4 | 199.8 |
| 139 | 27.8 | 88.9 | 200.0 | 100.0 | 199.8 |
| 140 | 28.0 | 87.9 | 200.0 | 101.8 | 199.9 |
| 141 | 28.2 | 88.9 | 200.0 | 102.6 | 199.9 |
| 142 | 28.4 | 90.6 | 200.0 | 100.8 | 200.0 |
| 143 | 28.6 | 91.0 | 200.0 | 103.8 | 199.9 |
| 144 | 28.8 | 92.5 | 200.0 | 104.7 | 199.9 |
| 145 | 29.0 | 104.4 | 200.0 | 121.6 | 199.9 |
| 146 | 29.2 | 200.0 | 200.0 | 200.0 | 200.0 |
| 147 | 29.4 | 200.0 | 200.0 | 199.9 | 199.9 |
| 148 | 29.6 | 200.0 | 200.0 | 199.9 | 199.9 |
| 149 | 29.8 | 200.0 | 200.0 | 199.9 | 199.9 |
| 150 | 30.0 | 200.0 | 200.0 | 200.0 | 200.0 |

</details>

## 7. Recommendation (AC5)

This section lays out the options and what the evidence says about each. **The choice is the maintainer's; no decision is made here**, and [0002](decisions/0002-base-on-orcaslicer-2.5.0.md) stands until a new decision record supersedes it.

| Option | For | Against | What would have to be true |
|---|---|---|---|
| **Stay on OrcaSlicer 2.5.0** | All existing audits, the M1 CI build and decisions 0003–0007 apply; G5 as written; Bambu and wide vendor coverage; smaller dependency list | The project stays paused on #62 until OCCT answers [upstream issue 1564](https://github.com/Open-Cascade-SAS/OCCT/issues/1564) or a patch-out route is chosen | A route for #62 (patch, replace, or wait) |
| **Switch to PrusaSlicer 3.x** | #62 does not apply; FFmpeg and CPython items disappear; PrusaSlicer is the G2 reference; a general override model (#65 option B) already exists; offline mode and YAML presets fit G3; built-in local MCP server | Beta, not feature-complete; 39 Prusa-only components to review, including unpinned `matdb` and EPL-2.0 Paho; Windows GMP/MPFR blocker unchanged; no Bambu or third-party printer profiles; new UI conflicts with G5 as written; all `docs/` audits restart | A stable 3.0 release; maintainer edits G5; a plan for non-Prusa printer profiles |
| **Hybrid: stay on Orca, take specific answers from Prusa 3.0** | Keeps the baseline. Two concrete candidates: (1) pin OCCT to a 7.6.x release as Prusa does, which would clear #62 if Orca 2.5.0 still builds and imports STEP with it; (2) use Prusa's `overrides_in` model and `consistent_surface` logic as the design reference for #65 | (1) is untested: Orca moved to OCCT 8.0.1 and patches `BRepMesh` for it (`deps/OCCT/OCCT.cmake:33-37`); whether 2.5.0 code needs 8.x APIs is **unknown**. Prusa's reason to stay on 7.6.1 (SPE-2257) is a quality bug in newer OCCT. Any code reuse needs its own provenance review | An OCCT 7.6.x build of the Orca baseline with a STEP import test; a decision record for #65 |

**Evidence and limits.** License, dependency and code facts are automated reads at the stated commits. Release-note statements (UI, offline mode, MCP defaults, feature completeness) are Prusa's own claims and were not checked by running the GUI. The slice comparison is one model, one printer profile and commanded feed rates only; it says nothing about print quality, which needs the physical comparison planned in #65. Prusa was run as a Windows binary under Wine; that a Linux build gives the same G-code is assumed, not shown. Orca's binary is upstream Flathub 2.5.0, not the fork's CI build.

**Open questions for the maintainer.**

1. Is clearing #62 by an OCCT downgrade (hybrid 1) worth a test build before anything else?
2. Does G5 ("keep OrcaSlicer's workflow") still hold, or is the UI open to change?
3. How much does Bambu and third-party printer coverage weigh against the licensing gains?
4. Would you track PrusaSlicer 3.0 to its stable release before deciding (a revisit trigger for 0002)?
