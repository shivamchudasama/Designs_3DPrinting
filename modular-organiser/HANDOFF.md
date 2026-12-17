# Modular drawer organiser: handoff

State of the project on 2026-12-17, written so a new chat can continue without the old one.

**Moved on 2026-12-18** from the B3D Labs Instagram repo (`Contents/ModularOrganiser/`) to `modular-organiser/` in `Designs_3DPrinting`. Older chat messages use the old paths.

**When to read this:** it carries context across long or heavy sessions. Read it only when a task needs that earlier context, and then only the section needed. The design itself is in `Model_S3/s3.py`, and printing in `Model_S3/PRINT_GUIDE.md`.

## 1. What this is

A 3D-printable, stackable drawer organiser, rebuilt as closely as possible to **VAULT** by USSA Design (with Alimp Design).

What the user asked for and decided:

- It is for **personal hobby printing only**. It is not a B3D Labs product: no posts, captions or sales copy for it.
- They want it **as close to the original as possible**. The reference is the Kickstarter page, above all section 5 (sizes, weights) and section 6.2 (newest prototypes).
- They know the official files are sold (personal licence Rs 8,400 on ussadesign.com when checked) and chose to rebuild it themselves.

**Nothing has been printed yet.** Every check so far was done on screen.

**Git:** this repo is public too. `modular-organiser/` was committed and pushed to `main` on 2026-12-18 at the user's request, so it is public. `sketch_v1.png` and the first version of the sketch script were pushed earlier to the Instagram repo and remain in its history.

## 2. Files

| Path | What it is | Status |
| --- | --- | --- |
| `Model_S3/` | The released S3 drawer module in 1F, 2F and 4F, plus roof and handle | **Current. Work here** |
| `sketch_v1.png`, `sketch_v2_*.png` | Early sketches of the reel prototype | Superseded. Script: `modular_organiser_sketch.py` |

`Model/`, the older prototype seen in the reel (155 mm wide, parts did not fit `Model_S3`), was removed on 2026-12-18. It was never committed, so it is not in git history.

Inside `Model_S3/`:

| File | Use |
| --- | --- |
| `s3.py` | All module parts and assemblies. Every dimension is here |
| `roof.py` | Gridfinity roof and handle, with their own checks |
| `print_s3.py` | Turns each part the way it prints, estimates weight, exports STL |
| `check_s3.py` | 118 checks: published sizes, lock, gear and racks, drawer travel, stacking |
| `lift_study.py` | Strength study of a 10 kg lift, for the roof and the 1F shell |
| `STL/` | 21 print files, already oriented |
| `s3_tower_with_roof.step`, `s3_1f_open.step` | For any CAD program |
| `s3_tower_with_roof.glb` | The same tower as a mesh for 3D viewers and Blender: 62 named, coloured parts, grouped by module. Bolts are not modelled |
| `animated.py`, `s3_tower_animated.glb` | The tower with two animations, `drawers` (14 s) and `explode` (20 s). Springs and clips do not flex in them, and bars and runners come off sideways for a compact picture |
| `xray.py`, `s3_tower_xray.glb` | X-ray copy of `s3_tower_with_roof.glb`: see-through bodies with drawn edges, mechanism in solid colours. Looks only, same shapes |
| `PRINT_GUIDE.md` | Quantities, supports, assembly order, carrying advice |
| `preview_s3.png` | Renders |

## 3. How to work on it

The models are build123d Python run by the `cad` tool (0.11.25 here). The matching skills are `text-to-cad:cad` and `text-to-cad:fea`.

From `modular-organiser/Model_S3`:

```powershell
cad server start
```
```powershell
cad run s3.py
```
```powershell
cad run check_s3.py
```
```powershell
cad run roof.py export
```
```powershell
cad run print_s3.py export
```
```powershell
python lift_study.py lift_study_out
```

After any change: run `s3.py`, then `check_s3.py`, then `roof.py` (it reuses the shell's joint and clip), then `print_s3.py export`. `lift_study.py` writes to the folder you name; delete that folder afterwards. It finds faces by position and stops with an error if the hooks have moved.

Other checks used, by document id (ids stay the same while the script path and function name do):

| Document | Id |
| --- | --- |
| `open_1f` | `e68e9f68-ea79-5e0e-9ac9-87bacc632f0e` |
| `open_4f` | `3f73b69c-6c25-56f7-91f2-86f0f1f43dd6` |
| `tower_with_roof` | `cd697bb8-cf56-5983-89b1-d8afddbe0f58` |
| `shell_1f` | `74ba553d-1a58-5ca1-b50f-478169ebbaad` |
| `roof` | `21c34781-428e-5f4b-be57-501a41a950e6` |

- Overlaps: `cad model interference <id>`
- Printability: `cad model dfm <id> --process printing --technology fdm --layer-height 0.2 --material pla`, using the `print_*` ids that `print_s3.py` prints
- Pictures: `cad model snapshot <id> out.png --preview --camera -40:25`
- GLB, after `roof.py` has run: `cad model export cd697bb8-cf56-5983-89b1-d8afddbe0f58 s3_tower_with_roof.glb --tolerance 0.05 --angle 10`
- Animated GLB: `cad run animated.py export`. Only the GLB holds the motion; the model's page and snapshots show the tower closed
- X-ray GLB, after exporting `s3_tower_with_roof.glb`: `cad run xray.py`. Colours and opacity per part are in `LOOKS` at its top

Two numbers at the top of `s3.py` tune the fit: `FIT` (0.30 mm, sliding parts) and `PRESS` (0.10 mm, tapped-in parts).

## 4. Where the numbers come from

| Source | What it gave |
| --- | --- |
| [Kickstarter](https://www.kickstarter.com/projects/ussa/vault-modular-stacking-toolbox-system) 5.1 | Sizes below |
| Kickstarter 5.2 | S3 weights: 1F 300 g, 2F 448 g, 4F 775 g, roof and extras 188 g. Print times 7:20, 10:22, 16:11, 5:17 h |
| Kickstarter 4.7 | X-ray animation of the lock: knob, racks, bolt positions, label slot |
| Kickstarter 3.1 and 3.3 | Exploded view and stacked view: runner, key, roof, handle |
| Kickstarter 6.2 | Newest prototypes with printed sizes |
| Kickstarter hardware list | M4 bolts 14 to 20 mm (fronts), M6 bolts 40 to 60 mm (roof handle) |
| [USSA product page](https://www.ussadesign.com/products/vault) | The same charts at higher resolution |
| [Design video](https://www.youtube.com/watch?v=QstEkNJhJKo) | 0:52 named prototypes, 3:12 spring with its D-shaped notch and post, 4:01 key and current design, 4:16 clip and latch plates in clear plastic, 4:56 old and new clip, 20:35 pads, 21:11 old and new runner |
| [Instagram reel](https://www.instagram.com/p/DeFMEN2KFCo/) | The older prototype only. The clip's outline was traced from it at 34.9 s |

**Published S3 sizes (mm):** width 164.8, length 146, heights 47 / 95 / 191, inside (H x L x W) 35 / 83 / 179 x 134 x 125. The model matches all of them.

**Newest prototypes against the model (mm):**

| Part | Maker | Model |
| --- | --- | --- |
| Runner | 143.70 x 27.37, slot about 98 long and 6.8 high | 143.4 x 27.2, slot 98.3 x 6.8 |
| Spring | 37.50 x 47.99 | 37.3 x 46.7 |
| Knob disc, oval | 35.75, 43.96 | same |
| Grip slot | about 22.8 x 7.9 | 22.8 x 7.9 |
| Clip | 81.30 x 76.29 with a tongue; the final one has a ring | 81.8 x 71.4 with a ring |

**Weight estimate** (two walls, 15 % infill, not from a slicer): 1F 376 g, 2F 518 g, 4F 799 g, roof 77 g, handle 54 g. About 75 g over the maker on 1F, 70 g on 2F and 24 g on 4F.

## 5. How it works

Axes in `s3.py`: x across, y back from the front (front plate y -9 to 0, shell 0.3 to 146.3), z up. The knob's centre is x 82.4, z 23.5. Each extra unit adds 48 mm. Stacked modules sit 5 mm apart.

- **Lock, two layers.** A quarter turn (1) puts the oval into slots in the shell's floor and roof, and (2) drives two toothed racks 18.85 mm sideways, behind ribs in the shell's side walls. Gear: module 1.2, 20 teeth. The oval's toothed flanks let it pass between the racks when the front is fitted. On 2F and 4F the oval reaches only the floor.
- **Knob.** One printed piece: oval, gear, notched disc, grip blade. A cap is tapped onto the blade. The disc is wider than the hole in the front plate, which holds the knob in. Two springs press bumps into the disc's four notches.
- **Springs.** Four pleats and a tapered one. An open D-shaped notch sits on a D-shaped post on the front plate, flat side towards the knob. Pleats 3.9 mm thick, 6 mm apart, measured from the maker's pictures (about 0.3 mm uncertain). By a simple beam estimate for PETG (2 GPa), about 8 N to push one bump out of its notch, at about 0.5 % strain.
- **Drawer travel.** The bar in the drawer's side slides 54 mm in the runner until a springy finger catches it. Then the runner slides 83.5 mm in the shell until the orange key stops it: 137.6 mm in all. Prising out the keys frees the drawer.
- **Stacking.** Set a module 33 mm too far forward, slide it back, and the clip's barbs snap behind the latch plates. Leaning edges stop it lifting. Fins at the back stop it sliding too far. The ring is meant to release it, which is untested.
- **Roof.** Uses the same joint and clip. Its top is a 3 x 3 Gridfinity grid. The handle stands on three Gridfinity feet, held by two M6 x 40 button-head screws from below.

**Our own design, because no source shows it:** underside hooks, runner brackets, the finger that catches the bar, rack ribs, gear tooth shape, all clearances, ribs that stop tall drawers leaning, the stiffening band under the shell's roof, plate thickness of the roof, bolt positions and grip shape of the handle.

## 6. Results so far

- `check_s3.py`: 118 checks pass. `roof.py`: all pass. No parts overlap in `open_1f`, `open_4f` or `tower_with_roof`.
- Printability: every part passes the rule check. Supports are needed on the knob, in the drawer's rack channels and under the shell's outside hooks.
- Lift at a steady 10 kg, solid plastic, 20 MPa allowed across layers: roof 6.6 MPa, shell 7.4 MPa, shell mouth bulges 1.1 mm. Jerks, drops, clips and screw grip are not covered. Advice given: print the roof, handle and shells with four walls if the tower is to be carried, and stay under 5 kg at first.

## 7. Mistakes already made, so they are not repeated

- The reel shows an older prototype, not the product. Do not take S3 sizes from it.
- The Kickstarter "Step 1, print all parts" photo shows a **larger module** (about M5), not S3. Reading it as S3 put the latch plates too close together until section 6.2 exposed it.
- The spring first had a closed round hole and one pleat too few, though section 6.2 shows an open notch. Fixed on 2026-12-18. Compare outlines with the picture, not only overall sizes.
- The renders are not true isometric views. Sizes read from them are rough, so prefer printed figures and the front x-ray.
- Section 6.2 is one looping animation with a tile per part. Its tiles do not all loop in step, and there are no visible dates. "Newest" was judged from the order, the video's OLD and NEW labels, and the finished product.

## 8. Differences that remain

- The maker's knob appears to be two pieces, a front and a "Keyhole Back". Ours is one, which keeps the disc from pulling apart but needs some support.
- The page says four bolts per front. The 1F here uses two, because the pictures show room for only two.
- "Length 146" is read as the shell without its 9 mm front plate, so a module is 155 mm deep. The page does not say which it is.
- The clip's ring is sized from video and sticks out about 8 mm behind the module.
- USSA lettering and the "align to connect" text are left off. Lock marks are plain rings.
- Our handle is about 41 mm deep, chunkier than theirs looks.
- Two archive parts are unused: a ring about 63 x 47 mm and a T-shaped plug about 50 mm wide. Neither was found in the finished S3 drawer.

## 9. What could come next

1. **Small fit-test pieces** before the long prints: short slices of shell, runner, bar and drawer side, a lock test with gear, rack and spring, and one stacking joint with a clip. Offered, not yet answered.
2. Print the small parts, then adjust `FIT` and `PRESS`.
3. Features not modelled: several small drawers or fronts in one 4F shell, dividers for the 10.5 mm floor grid, hinged-lid boxes ("sustainers"), and the M, L and XL widths or longer depths (x4 to x7).
4. Closer to the original: a two-piece knob, lighter 1F and 2F shells, label text.
