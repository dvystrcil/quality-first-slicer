# OpenSSL 3.5.10 provenance and licence review

**Status:** source, hash, signature and licence reviewed. Nothing is built yet. Not a legal determination. **Not approved** ([AGENTS.md](../AGENTS.md) §6) until the maintainer signs off; see [§7](#7-approval)
**Serves:** [OrcaSlicer#53](https://github.com/dvystrcil/OrcaSlicer/issues/53), criterion AC1
**OrcaSlicer revision:** fork `baseline-2.5.4` at `8eb773f47e`, and the published release [2.5.4-4](https://github.com/dvystrcil/OrcaSlicer/releases/tag/qfs-2.5.4-4)
**Reviewed:** 2026-12-26

## 1. Recommendation

**Replace OpenSSL 1.1.1w with OpenSSL 3.5.10.** It is the only long-term release that OpenSSL still supports, until **2030-04-08**. Its licence is Apache-2.0.

**The one decision for the maintainer:** approve OpenSSL 3.5.10 under Apache-2.0, **and** ship the Linux FFmpeg libraries under LGPL 3.0 or later instead of LGPL 2.1 or later?

The two go together. The Linux FFmpeg contains OpenSSL, and FFmpeg's own licence file calls Apache-2.0 incompatible with LGPL 2.1 but not with version 3. One FFmpeg build option, `--enable-version3`, makes the change. [§4](#4-ffmpeg-the-one-open-point) gives the reasons and the alternatives.

Everything else that links OpenSSL accepts Apache-2.0 without a change ([§3](#3-licence)).

## 2. Release, source and signature

### Why 3.5

From OpenSSL's [release strategy](https://openssl-library.org/policies/releasestrat/index.html) (last modified 2026-05-07) and [download page](https://openssl-library.org/source/index.html), read on 2026-12-26:

| Series | Supported until | Long-term | Choice |
|---|---|---|---|
| 4.1 | 2027-11-23 | no | No: 11 months left |
| 4.0 | 2027-05-14 | no | No: under 5 months left, and a new major version may break the API |
| **3.5** | **2030-04-08** | **yes** | **Yes** |
| 3.0 | ended | was | No longer supported |
| 1.1.1 (ours) | ended 2023-09-11 | was | [End of life](https://openssl-library.org/post/2023-09-11-eol-111/) |

In the final year of a long-term series, OpenSSL commits to security fixes only. The next long-term release is due in April 2027. OpenSSL promises the same API and ABI within major version 3, so later 3.5.x updates should be small.

### Source and checks

| Item | Value |
|---|---|
| Version | 3.5.10, released 2026-12-01 |
| Archive | `https://github.com/openssl/openssl/releases/download/openssl-3.5.10/openssl-3.5.10.tar.gz` (53,337,293 bytes) |
| SHA-256 | `809c73022dfbda5dc7c6c6908cb838d59cbbace61c02f4e6b5cbf0b3c456ca03` |
| Tag and commit | `openssl-3.5.10` → `938b2b47eb2a7c2d12fd0f23aa14b560249883ca` |

We downloaded the archive and read it. We did not run or build anything from it.

| Check | Result |
|---|---|
| SHA-256 of the download, OpenSSL's `.sha256` file, and the digest GitHub lists | **PASS**, all the same |
| PGP signature of the archive (`.asc`) | **PASS**, good signature of 2026-12-01 by subkey `C46E D3F2 CBEF DA1F DAAD A442 64ED 7B1D CCE7 1CB2` |
| Primary key | **PASS**, `B146 647E 45A7 B339 47AB 226B 2A2C 87D1 6169 2D40`, the fingerprint the download page names as the trust anchor |
| Same key from a second place | **PASS**, keys.openpgp.org gives the same primary key and subkey |
| Link to OpenSSL's previous key `BA54 73A2 … 81EF` | **PASS**, it signed the new key on 2026-06-01 |
| PGP signature of the Git tag | **PASS**, same subkey. GitHub shows the tag as unverified because it does not know the key |
| Archive against the Git commit | **PASS**, all 5,785 files in the archive are identical to the commit. The archive leaves out 58 files: repository settings, CI and release scripts, and one `.gitignore` of a test |

**Limits of these checks.** `gpg` reports the key as "not certified with a trusted signature". That means nobody we know in person vouched for it: the trust rests on OpenSSL's website, the key server and the old key. We did not reproduce the archive.

**Use the release archive, not the tag archive.** Today's pin is a `/archive/` file, which GitHub generates and OpenSSL does not sign. The release archive above is the signed one.

## 3. Licence

### What changes

| | 1.1.1w | 3.5.10 |
|---|---|---|
| Licence | OpenSSL License **and** SSLeay License, both apply | Apache License 2.0 |
| Licence file | `LICENSE` | `LICENSE.txt`, SHA-256 `7d5450cb2d142651b8afa315b5f238efc805dad827d91ba367d8516bc9d49e7a` |
| Advertising clause | yes | no |
| Patent terms | none | patent grant, which ends for a party that sues over patents in the work |

`LICENSE.txt` has the words of [Apache's text](https://www.apache.org/licenses/LICENSE-2.0.txt), without the "how to apply" appendix and with one `https` link. OpenSSL [states](https://openssl-library.org/source/license/index.html) that Apache-2.0 applies to 3.0 and later. The archive has no `NOTICE` file, so there is no notice text to pass on.

In `crypto`, `ssl`, `providers` and `include`, five files have no licence header: `crypto/quic_vlint.c`, `ssl/quic/quic_record_shared.c`, `ssl/quic/quic_channel_local.h`, `ssl/quic/cc_newreno.c` and `crypto/chacha/asm/chacha-ia64.pl`. We found no other terms in what we read of them, and take them as covered by `LICENSE.txt`. We did not read every file.

The archive also holds `Text::Template` 1.56 (GPL 1 or later, or Artistic), a Perl module used only while building. 1.1.1w has it too. The folders for OpenSSL's external test projects are empty.

### Compatibility

| Combined with | Its licence | Established | Result |
|---|---|---|---|
| **QFS itself** | AGPL 3.0 (`LICENSE.txt` in the fork) | The [FSF](https://www.gnu.org/licenses/license-list.html#apache2) and [Apache](https://www.apache.org/licenses/GPL-compatibility.html) both say Apache-2.0 code can go into a GPL 3 work. The FSF [says](https://www.gnu.org/licenses/license-list.html#AGPLv3.0) the AGPL 3 is effectively GPL 3 plus a paragraph in section 13 | Compatible |
| **libcurl** 7.75.0 | curl licence (MIT style, permissive) | `COPYING` asks for its notice to be kept and sets no terms for other libraries | No conflict found |
| **Python** 3.12.16 (`_ssl`, `_hashlib` on Linux) | PSF licence | The [FSF](https://www.gnu.org/licenses/license-list.html#Python) lists it as GPL compatible. CPython's own Windows build already ships OpenSSL 3 | No conflict found |
| **libdatachannel**, libjuice | MPL 2.0 | [MPL 2.0 §3.3](https://www.mozilla.org/en-US/MPL/2.0/) allows a larger work under other terms if the MPL files stay under the MPL | No conflict found |
| **Boost** (Asio, Beast) | Boost licence (permissive) | Permissive; the slicer includes its TLS headers | No conflict found |
| **FFmpeg** on Linux | LGPL 2.1 or later | Sources disagree | **Needs a decision**, see [§4](#4-ffmpeg-the-one-open-point) |
| FFmpeg on Windows x64 | LGPL 2.1 or later | It uses Windows' own TLS (`--enable-schannel`), not OpenSSL | Not affected |

- **Opinion, not settled:** the FSF and Apache pages speak of GPL 3. Reading them as valid for the AGPL 3 is our step. It is a small one, because the FSF [says](https://www.gnu.org/licenses/gpl-faq.html#AllCompatibility) its GPL 3 compatibility statements hold for the AGPL 3 as well.
- **GPL 2 only code would be a problem.** The FSF says Apache-2.0 is not compatible with GPL 2. ADMesh is GPL 2 **or later**, so version 3 can be chosen ([review](admesh-gpl-notice-review.md)). A text search of the fork for "GPL 2 only" wording found nothing. That search is weak evidence.

### The change also removes a problem

The FSF [calls](https://www.gnu.org/licenses/license-list.html#OpenSSL) the licence of 1.1.1 "incompatible with the GNU GPL". A project can give special permission to link it, but we found none in the fork's `LICENSE.txt` or `README.md`. So the releases we publish today carry a licence question that 3.5.10 does not have. Whether today's releases break the AGPL is a legal question that this review does not answer.

### What we must ship

Apache-2.0 §4 asks us to pass on the licence text and to mark files we change. The build copies every `LICENSE*` file ([`deps/licence_texts.cmake`](https://github.com/dvystrcil/OrcaSlicer/blob/baseline-2.5.4/deps/licence_texts.cmake)), so `LICENSE.txt` should be picked up without a change. The next slice must confirm it in the built files. We plan no patches.

## 4. FFmpeg: the one open point

On Linux, `libavformat` contains a copy of OpenSSL. FFmpeg's sources give two answers about OpenSSL 3 together with LGPL 2.1:

| Source, FFmpeg n7.0.3 | What it says |
|---|---|
| [`LICENSE.md`](https://github.com/FFmpeg/FFmpeg/blob/n7.0.3/LICENSE.md), on Apache-2.0 libraries such as mbedTLS | Apache-2.0 "is incompatible with the LGPL v2.1 and the GPL v2, but not with version 3 of those licenses". To combine them, pass `--enable-version3` |
| The same file, on OpenSSL by name | "incompatible with the GPLv2 and v3. To the best of our knowledge, they are compatible with the LGPL." |
| [`configure`](https://github.com/FFmpeg/FFmpeg/blob/n7.0.3/configure#L7076-L7078), lines 7076 to 7078 | With OpenSSL 3 it demands `--enable-version3` only if GPL parts are enabled. Our build has none, so it would accept LGPL 2.1 without a message |

The OpenSSL sentence describes the **old** licence. It is already in FFmpeg 4.2 and 4.4, which came out before OpenSSL 3.0, and it contradicts the FSF on GPL 3. So we do not rely on it.

**Established:** FFmpeg's code is "version 2.1 or later", so we may choose version 3 ([LGPL 2.1 §13](https://www.gnu.org/licenses/old-licenses/lgpl-2.1.txt)). LGPL 3 is GPL 3 plus extra permissions, and the FSF says GPL 3 accepts Apache-2.0. The FSF's table also allows an LGPL 3 library in a GPL 3 or AGPL 3 program.

**Not settled:** whether LGPL 2.1 really forbids this combination. Linking another library may or may not make one "work based on the Library". The FSF page names only the GPL, and we found no FSF statement about Apache-2.0 and LGPL 2.1. FFmpeg's statement is its own view.

| Option | For | Against |
|---|---|---|
| **A. Build the Linux FFmpeg with `--enable-version3`** (recommended) | Follows FFmpeg's written rule for Apache-2.0 libraries. Avoids the unsettled question | The Linux libraries become LGPL 3 or later, while Windows stays at 2.1 or later. The FFmpeg approval of 2026-12-24 covers 2.1 or later, so it needs a new one |
| B. Keep LGPL 2.1 or later | No change to FFmpeg. Its `configure` allows it, and upstream OrcaSlicer did this ([#17293](https://github.com/OrcaSlicer/OrcaSlicer/pull/17293)) | Rests on the unsettled question |
| C. Build FFmpeg without OpenSSL | No combination at all | FFmpeg loses `https` on Linux unless another TLS library replaces it. That is new work and a new review |

With option A, the licence texts already ship: `share/licenses/FFMPEG/` in the 2.5.4-4 AppImage holds `COPYING.LGPLv3` and `COPYING.GPLv3`. The obligations stay close to those of 2.1: notices, licence texts, source, and libraries that a user can replace. LGPL 3 adds installation information in some cases (§4e).

## 5. What we ship today

`deps/OpenSSL/OpenSSL.cmake` downloads 1.1.1w (lines 88 and 89) and builds it as a static library. Each program or library that uses it gets its own copy.

| Consumer | Linux x86_64 | Windows x64 | Where it is set |
|---|---|---|---|
| The slicer program | 1.1.1w | 1.1.1w, in `OrcaSlicer.dll` | `CMakeLists.txt` 824, `src/libslic3r/CMakeLists.txt` 751 |
| ↳ libcurl 7.75.0 | from the program | from the program | `deps/CURL/CURL.cmake` 29, 45 |
| ↳ libdatachannel 0.24.5 (printer camera) | from the program | from the program | `deps/DataChannel/DataChannel.cmake` 34, 35 |
| ↳ Boost Asio and Beast (Moonraker over TLS) | from the program | from the program | `MoonrakerPrinterAgent.cpp` |
| FFmpeg `libavformat` | 1.1.1w | none, uses Schannel | `deps/FFMPEG/FFMPEG.cmake` 77, 45 |
| Python `_ssl`, `_hashlib` | 1.1.1w | **3.0.16**, CPython's prebuilt DLLs | `deps/python3/python3.cmake` 343, 100 |

**How it was checked.** We searched the published 2.5.4-4 files for OpenSSL version text: every file of the Windows zip, and the main program of the AppImage. `libavformat` and `_ssl` come from the same search of 2.5.4-3, recorded in OrcaSlicer#53, and `_hashlib` from the [CPython review](cpython-pybind11-provenance-license-review.md). This answers that issue's open question about the Windows program.

Three more pins outside the main file:

- `deps/CMakeLists.txt` 352: Flatpak builds may use a system OpenSSL `1.1...<3.2`, a range that excludes 3.5.
- `scripts/flatpak/com.orcaslicer.OrcaSlicer.yml` 279 to 283: its own 1.1.1w pin.
- `deps/OpenSSL/openssl/`: hand-written CMake files for the old version.

**Python on Windows is a separate gap.** Its 3.0.16 is not 1.1.1, so it does not fail AC2. But the 3.0 series is no longer supported either, and this change does not replace it. CPython 3.12.16 itself still names 3.0.16.

**Security.** OpenSSL's [list for 1.1.1](https://openssl-library.org/news/vulnerabilities-1.1.1/index.html) names 36 CVEs numbered after CVE-2023-4807, the fault that 1.1.1w fixed. Public users get no fixes for them. Which of them QFS can reach was not examined.

## 6. Hand-off list for the build slice

Facts and risks to check, not a design. Upstream OrcaSlicer moved to OpenSSL **3.5.9** and curl **8.23.0** in [#17293](https://github.com/OrcaSlicer/OrcaSlicer/pull/17293), merged 2026-11-10. Our baseline does not have it. "Upstream" below means that pull request's own report; we did not repeat its tests.

| Topic | What to expect |
|---|---|
| **Old printers: TLS 1.0 and 1.1** | OpenSSL 3 allows them only at security level 0. A printer that speaks nothing newer stops connecting. This needs a release note |
| **Old printers: weak keys** | The default security level goes from 1 to 2, which refuses RSA and DH keys under 2048 bits. Upstream sets `-DOPENSSL_TLS_SECURITY_LEVEL=1` to keep the old level. That is a security choice, so record it. Upstream measured that with certificate checks off, which is the default in `Http.cpp` 217 and 218, the two levels differ only for 1024-bit DH |
| **Old servers** | OpenSSL 3 refuses servers without secure renegotiation (RFC 5746). It also reports a connection cut without a TLS close as an error |
| **Bigger first message** | 3.5 offers a post-quantum key (X25519MLKEM768) by default, which makes the TLS ClientHello larger. Test it against real printers |
| **Deprecated functions** | `MD5_Init`, `MD5_Update` and `MD5_Final` still exist but give warnings: `bbs_3mf.cpp`, `utils.cpp`, `PrinterFileSystem.cpp`. One-call `HMAC()` is not deprecated. The non-GCC builds use `-Werror`, with dependency headers exempt |
| **Legacy provider** | MD4, RC4, DES and similar moved to a separate module that is not loaded by default. We found no use in the slicer's OpenSSL calls (MD5, SHA-256, HMAC, AES-GCM, certificates). Plugins that use Python's `hashlib` could notice |
| **Engines** | Deprecated in 3.x and still present in 3.5; removed in 4.0. We found no engine calls in `src` |
| **curl** | We have no evidence that curl 7.75.0 (2021) builds or works with 3.5. Upstream moved curl too. curl 8.18 and later need OpenSSL 3. A curl update needs its own licence record |
| **curl version checks** | `Http.cpp` 241 and 460 test `MAJOR >= 7 && MINOR >= N`, which gives the wrong answer for 8.x. Upstream corrected this |
| **Certificate store (CA)** | Linux: `Http.cpp` sets `SSL_CERT_FILE` to the distribution's file at startup. Keep it, and test the bundled Python with it. macOS uses `--openssldir=/etc/ssl` |
| **Hidden symbols** | Keep `-fvisibility=hidden` on Linux. The process also loads the system's OpenSSL 3, and now both copies have the same major version |
| **Install folder** | Keep `--libdir=lib`. Without it, Python silently links the system's OpenSSL |
| **CMake files** | 3.x installs its own `lib/cmake/OpenSSL`. On Windows that is the same folder as our hand-written `lib/cmake/openssl`. Upstream deleted ours |
| **Build options** | `no-dynamic-engine` has an effect only in a shared build. `no-ssl3-method` is already the default. `no-tests` shortens the build |
| **FFmpeg** | If option A is approved: add `--enable-version3` for Linux only. The Windows script `build_msvc.sh` stops unless the licence is "LGPL version 2.1 or later". Check the licence on Linux in the same way |
| **Old build trees** | Python's `_ssl` and `_hashlib` must link again after the change. `python3.cmake` 380 and following handles this; confirm it |
| **Proof for AC2** | Search every file for `OpenSSL 1.1.1`. `python/Lib/ssl.py` and `hashlib.py` contain that text in comments or messages, so look at the binaries |

## 7. Approval

**Not approved yet.** The maintainer decides:

- [ ] OpenSSL 3.5.x under Apache-2.0, starting with 3.5.10, **with** the Linux FFmpeg under LGPL 3.0 or later (option A).

If the answer is option B or C, change §4 and this line before the build work starts. Later 3.5.x patch releases keep the approval if the licences stay the same ([AGENTS.md](../AGENTS.md) §6).

## 8. Still open

1. Whether LGPL 2.1 forbids linking Apache-2.0 code (§4). Option A avoids the question.
2. Whether QFS can be attacked through a known 1.1.1 fault (§5).
3. Python on Windows keeps OpenSSL 3.0.16 (§5).
4. Whether 3.5.10 builds and works in QFS. No build was made for this review.
5. Flatpak and macOS were read in the build files only. QFS releases neither.

This is a technical source and licence review, not legal advice.
