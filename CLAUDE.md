# CLAUDE.md

## Routine

After a **significant change** — one that makes something in this file wrong or incomplete (files added/renamed/reorganized, a new convention adopted, git/LFS setup changed) — say which section is affected and ask:

> Would you like to modify `CLAUDE.md` accordingly?

Do not ask on turns that change nothing here (questions, inspection, small edits that fit existing conventions). Keep this file lean — only what's needed to understand the repo.

## Repository nature

I'm going to design different 3D models for my 3D printing business. This repo tracks those designs.

No designs yet, and no build system, tests or dependencies — do not fabricate commands for them.

## Layout

Only `CLAUDE.md` and `.gitattributes` so far. No folder convention has been chosen; record it here when the first design lands.

## Design tools

**Use OpenSCAD for all parametric designs.** CLI, with the fast Manifold backend:

```
"C:/Program Files/OpenSCAD (Nightly)/openscad.com" --backend=Manifold -o part.stl part.scad
```

- BOSL2 is available (`include <BOSL2/std.scad>`); it resolves through the `OPENSCADPATH` environment variable, not OpenSCAD's own library folder.
- The `text-to-cad:cad` skill writes build123d Python, not OpenSCAD. Use it only when asked, or for what OpenSCAD cannot do (e.g. STEP export).

## Git

Remote `github.com/shivamchudasama/Designs_3DPrinting`, default branch `main`.

- The repo is **public**: anything pushed is visible to everyone, history included. There is no license file.
- Binaries are tracked with **Git LFS** (`.gitattributes` routes `*.stl`, `*.3mf`, `*.pdf`). A new binary extension needs a `.gitattributes` entry **before** its first commit, or it lands in history as a full blob.
- `*.png` is a **deliberate exception** — small doc images are cheaper as ordinary blobs than as LFS storage/bandwidth, which is the scarce resource (free tier: 1 GB storage, 1 GB/month).
