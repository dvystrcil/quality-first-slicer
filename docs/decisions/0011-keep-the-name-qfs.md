# 0011: Keep the name Quality-First Slicer (QFS)

**Status:** Accepted
**Date:** 2026-12-22
**Decided by:** maintainer, 2026-12-22. Claude ran the searches and drafted this record.
**Time spent:** about ten minutes. We write this down so nobody thinks it was less.

## Context

This slicer is a fork of OrcaSlicer, and it should not be mistaken for OrcaSlicer. There was a running joke about renaming it "Dolphin". Just before the first public release, the joke was briefly a plan: a name is cheap to change before people have it installed, and a nuisance afterwards.

So we looked at the sea animals first, and then at what the name is for.

## The names we did not choose

| Name | For | Against |
|---|---|---|
| **Dolphin** | An orca is a dolphin, the largest one, so it is even correct | Taken, twice, by slicers built on OrcaSlicer: [DolphinSlicer/DolphinSlicer](https://github.com/DolphinSlicer/DolphinSlicer) (in the browser) and [Nandaje/DolphinSlicer](https://github.com/Nandaje/DolphinSlicer) (Android). Dolphin is also KDE's file manager and a GameCube and Wii emulator. The point was to avoid a mix-up, not to pick a new one |
| **Porpoise** | Related to the orca, but not a dolphin. We found no slicer with this name | It is a pun, and the pun is its purpose. Every bug report would ask if it happened on porpoise |
| **Narwhal** | Easy to say. Comes with its own nozzle | [Narwhal3D](https://www.narwhal3d.com/services) is a 3D-printing service that also offers slicer setup. Same mix-up, different animal |
| **Beluga** | Easy to say. We found no slicer with this name | Says nothing about the program, except perhaps caviar |
| **Vaquita** | Distinctive. We found no slicer with this name | Hard to spell, and hard to say if you have only read it |
| **Commerson** | A real dolphin (Commerson's dolphin) that nobody has used on GitHub for a slicer | You had to read the brackets |

## Decision

**Keep Quality-First Slicer, QFS for short.**

It is the plainest name on the list, and the only one that says what the project set out to do: put print quality first ([goals](../goals.md), [product vision](../product-vision.md)). A sea animal would say what the project was forked from. This name says why.

It also passes the test that started this: nobody will confuse it with Orca.

## What we checked, and what we did not

On 2026-12-22 we searched GitHub repositories for each name with "slicer", and the web for every name except Commerson. "We found no slicer" means that and no more. We did not do a trademark search, for these names or for QFS.

## Consequences

- Nothing is renamed: the program, the AppImage, the `qfs-*` release tags and the `QualityFirstSlicer` configuration folder stay as they are.
- The dolphin jokes may continue.

## When to look at this again

If someone with an earlier claim to the name asks, or if the project stops putting quality first. In the second case, the name is not the problem.
