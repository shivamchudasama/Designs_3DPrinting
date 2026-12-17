# CLAUDE.md

## Rules

- **Answer precisely and briefly.** Elaborate only when asked.
- **Answer only when more than 90% confident; never hallucinate.** Otherwise check first, or say it is not known.
- **After every critical change, update this file** without asking, and say which section changed. Critical means it makes something here wrong or incomplete: files added/renamed/reorganized, a new convention adopted, git/LFS setup changed. Keep this file lean.
- **Always prepare an animated GLB for every design**, showing both the assembly and the motion, and rebuild it after every change to the `.scad`. See [Animated GLB](#animated-glb).

## Repository nature

I'm going to design different 3D models for my 3D printing business. This repo tracks those designs.

No build system or tests — do not fabricate commands for them. `tools/` needs Python with `numpy` and `trimesh`.

## Layout

One folder per design, named in kebab-case: `<design>/<design>.scad` is the source, next to its exported STLs (`<design>-<part>.stl`) and Bambu projects (`<design>.3mf`, `<design>-test.3mf` for the test piece), and its animation (`<design>.motion.json` → `<design>.glb`). Re-export them after every change to the `.scad`.

- `fuel-bill-wallet/` — hinged case for fuel bills in a car armrest, held shut by two 5 × 2 mm magnets; prints in place, no supports, one pause for the magnets. Not test-printed yet.
- `modular-organiser/` — stackable drawer organiser, hobby use only; current work is in `Model_S3/`. Made in build123d, so the OpenSCAD and `motion.json` rules do not apply. **Committed locally but deliberately not pushed: ask before pushing any branch that contains it.** Its `HANDOFF.md` carries context across long or heavy sessions. It is large, so **read it only when the task cannot be done without that earlier context**, and then only the section needed. Keep it current when the design changes.
- `tools/scad_to_glb.py` — builds the animated GLB for any design.
- `tools/add_pause.py` — adds a print pause to a Bambu project, for parts that go in mid-print. Run it after **every** re-export of such a `.3mf`; the export drops the pause.

## Design tools

**Use OpenSCAD for all parametric designs.** CLI, with the fast Manifold backend:

```
"C:/Program Files/OpenSCAD (Nightly)/openscad.com" --backend=Manifold -o part.stl part.scad
```

- BOSL2 is available (`include <BOSL2/std.scad>`); it resolves through the `OPENSCADPATH` environment variable, not OpenSCAD's own library folder.
- The `text-to-cad:cad` skill writes build123d Python, not OpenSCAD. Use it only when asked, or for what OpenSCAD cannot do (e.g. STEP export).

### Skills

Two installed plugins do the OpenSCAD work. Run their scripts with `python`, not `python3` (on this PC that is an MSYS Python without the packages).

- **`3d-print-designer`** — functional parts. Run its `verify-model.py` on every model with `--build-volume 325x320x320`, and export Bambu projects with `--printer H2D`. For ASA add `--filament "Bambu ASA @BBL H2D 0.4 nozzle"`; it has no ASA guide of its own.
- **`gridfinity-workshop`** — Gridfinity bins, baseplates and photo-traced tool bins. Set `OPENSCAD="C:/Program Files/OpenSCAD (Nightly)/openscad.com"` for its scripts; the library is in `~/gridfinity_extended_openscad`. Do not run its `setup_env.sh`: it installs a second OpenCV over the existing one.

Where a skill disagrees with this file, **this file wins** — the clearances below in particular. `3d-print-designer` also calls for design reviews by sub-agents: **ask before running any**.

### Animated GLB

```
python tools/scad_to_glb.py <design>/<design>.scad
```

- It exports the `.scad`'s `part` values named in `<design>.motion.json` and animates them; the script's header documents the keys. Use one clip: parts coming together first, then the product in use.
- Pivots and bend boxes in the JSON are plain numbers, so update them when the geometry moves.
- Check frames in a three.js viewer before handing over. VTK's importer ignores bending (morph targets).

## Printer and design defaults

Bambu Lab **H2D** with AMS 2, 0.4 mm nozzle. Mostly PLA, PETG and ASA. Sliced in Bambu Studio.

Build volume (X × Y × Z, from Bambu Studio's H2D 0.4 profile): **325 × 320 × 320 mm** with one nozzle, **300 × 320 × 320 mm** where both nozzles reach. Stay 5–10 mm under to leave room for a brim.

Defaults, unless a design has a reason to differ:

- 0.2 mm layers; walls at least 1.2 mm, 2 mm or more where they carry load; overhangs up to 45° from vertical without supports.
- Clearance **per side** (double it on a diameter): 0.15 mm for parts that fit together without rotating, 0.30 mm rotating, 0.40 mm for large rotating journals.
- ASA shrinks ~0.4–0.7 %: if parts bind, raise the clearance rather than rescaling. Large flat ASA parts need a brim.

**The clearances are starting points, not measured.** They come from the ASA design in `CableWinder_3DPrinting` and are unconfirmed for PLA and PETG. Make them named parameters in every design, and replace them here once a test print gives real numbers.

## Git

Remote `github.com/shivamchudasama/Designs_3DPrinting`, default branch `main`.

- The repo is **public**: anything pushed is visible to everyone, history included. There is no license file.
- Binaries are tracked with **Git LFS** (`.gitattributes` routes `*.stl`, `*.3mf`, `*.pdf`, `*.glb`, `*.step`). A new binary extension needs a `.gitattributes` entry **before** its first commit, or it lands in history as a full blob.
- `*.png` is a **deliberate exception** — small doc images are cheaper as ordinary blobs than as LFS storage/bandwidth, which is the scarce resource (free tier: 1 GB storage, 1 GB/month).
