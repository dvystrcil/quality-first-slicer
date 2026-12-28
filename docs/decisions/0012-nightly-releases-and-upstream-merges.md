# 0012: One lasting branch, nightly releases, and merged OrcaSlicer updates

**Status:** Accepted
**Date:** 2026-12-27
**Decided by:** maintainer, 2026-12-27, from options that Claude prepared. Changed the same day: a clean OrcaSlicer update merges without a person.

## Context

The first releases (2.5.4-1 to 2.5.4-5) were made by hand: push a tag, wait for the draft, publish it. Security fixes and other changes waited for somebody to do that.

An OrcaSlicer update was more work. For 2.5.4 we made a new branch, replayed all 18 QFS commits on it, changed the default branch, and changed its name in about ten files. OrcaSlicer makes a point release every one or two weeks.

## Decision

1. **One branch, `qfs`, for every OrcaSlicer version.** It is the old `baseline-2.5.4`, renamed. `version.inc` says which OrcaSlicer version it holds.
2. **An OrcaSlicer point release is merged, with a merge commit.** A workflow opens the pull request, and merges it when every check passed, the Windows build included. A person decides when:
   - the merge has a conflict, or somebody changed the branch
   - a check failed, or is still missing after a day
   - a bundled library changed, because its licence must be checked
   - upstream adds files to a folder that QFS deleted, or a new scheduled workflow
3. **Every night, QFS releases itself** if something that users download changed since the last public release and all tests pass. The release is public without another approval.
4. **A daily check looks up the bundled libraries** in the public vulnerability database [OSV](https://osv.dev), and keeps one issue per library.

```mermaid
flowchart LR
    U[OrcaSlicer 2.5.x release] -->|daily check| P[Pull request]
    V[OSV vulnerability data] -->|daily check| I[Issue per library]
    I --> F[Fix as a pull request]
    P -->|clean and all checks green| Q[Branch qfs]
    P -->|conflict, failure or changed library| M[Maintainer decides]
    M --> Q
    F -->|maintainer merges| Q
    Q -->|every night, if something changed| B[Build and test]
    B -->|all green| R[Public release]
    B -->|failure| X[Issue: the release failed]
```

## Alternatives

- **A new branch for each version, with the replay automated.** The history stays linear, but every update needs a new default branch, protection rules and names, and an old conflict can come back each time.
- **The maintainer merges every update.** This was the first choice, because 2.5.4 changed grid supports and vase mode on a Neptune 4 Pro, and no check in CI compares G-code. The maintainer then chose full automation and accepted that risk.
- **Nightly drafts or pre-releases.** Rejected: somebody would still have to publish each one.

## Consequences

- **Merging into `qfs` is releasing.** An OrcaSlicer update without a conflict can become a public release without a person looking at it. The checks build and test it, but a change in how prints come out can get through.
- **Never squash or rebase an OrcaSlicer update.** Git would then not know that the upstream commits are in, and the next update would conflict with all of them. The update workflow stops with an error if that happened. Other pull requests are squashed as before.
- **What QFS deleted stays deleted** ([0009](0009-delete-cad-source.md)). If upstream adds files to a deleted folder, the pull request is a draft and lists them.
- **A licence problem can now reach a public release overnight.** The licence check in the build stops a missing text, not a changed licence. So a dependency pull request must have its review before it is merged.
- **A new series, such as 2.6, is not merged automatically.** The workflow opens an issue. It needs a plan of its own.
- **The library check has gaps.** OSV has no data for some libraries, and vendored code in `deps_src/`, Ubuntu packages and Microsoft files are not looked up. `scripts/library_watch.py` in the fork lists what it does not cover, and why.
- Users can be offered an update every day. Each release says what changed.

## Where it is

| What | Where |
|---|---|
| Nightly release | [`qfs-nightly.yml`](https://github.com/dvystrcil/OrcaSlicer/blob/qfs/.github/workflows/qfs-nightly.yml), [`qfs-release.yml`](https://github.com/dvystrcil/OrcaSlicer/blob/qfs/.github/workflows/qfs-release.yml) |
| Library check | [`qfs-library-watch.yml`](https://github.com/dvystrcil/OrcaSlicer/blob/qfs/.github/workflows/qfs-library-watch.yml) |
| OrcaSlicer updates | the maintainer's private infrastructure repository. It needs a key that a public repository must not have |

## When to look at this again

- A nightly release breaks printing for somebody: consider a waiting time or a G-code comparison before publishing.
- Users complain about too many updates.
- OrcaSlicer 2.6 is released.
