# S3 drawer module: printing and assembly

Built from the sizes on the VAULT Kickstarter page. Width 164.8, shell length 146 (155 with the front plate), heights 47 / 95 / 191 mm, inside 35 / 83 / 179 x 134 x 125 mm.

Files in `STL/` already stand the way they print. Layer 0.2 mm, 0.4 mm nozzle, 2 walls, 15 % infill. PETG suits the clip, springs and runners, which bend; PLA is fine for the rest.

## For each module

| File | 1F | 2F | 4F | Supports |
| --- | --- | --- | --- | --- |
| shell_1f / _2f / _4f | 1 | 1 | 1 | Under the hooks and latch plates on the outside |
| drawer_1f / _2f / _4f | 1 | 1 | 1 | In the two rack channels in the front wall |
| front_plate_1f / _2f / _4f | 1 | 1 | 1 | None |
| knob | 1 | 1 | 1 | Under the disc |
| grip_cap, label, clip | 1 each | 1 each | 1 each | None |
| spring_x2, rack_x2, slide_bar_x2 | 2 each | 2 each | 2 each | None |
| runner_left, runner_right | 1 each | 1 each | 1 each | None |
| key_x2 | 2 | 4 | 8 | None. Only the bottom pair works as a stop, the rest fill the slots |
| M4 x 14 mm screws | 2 | 4 | 4 | |

## Print these first

Knob, two racks, two springs, front_plate_1f, one runner, one slide bar and one key. They show whether the gear, the clicks and the sliding fit suit your printer. If not, change `fit` (sliding parts) or `press` (tapped parts) at the top of `s3.py`, then run `cad run print_s3.py export`.

## Assembly

1. Set both springs on the front plate's D-shaped posts, open side of the notch towards the knob. Push the knob in from behind with the grip lying flat, bumps in its notches.
2. Lay the racks in the channels in the drawer's front wall: the top one with its thin tongue to the left, the bottom one with its tongue to the right, teeth facing each other, tongues level with the ends of their channels pulled 15 mm inside the drawer's sides.
3. Slide the two bars into the drawer's side slots from the front, stepped-down end forward.
4. Put the front plate on, grip still flat, so the knob's gear drops between the racks. Turn the grip: both tongues should come out of the drawer's sides. Drive the screws from inside the drawer.
5. Tap the grip cap on and slide the label into its slot.
6. Slide the runners over the bars from the back until the finger at their front clicks.
7. Grip flat, push the drawer with its runners into the shell. Press a key into each bottom side slot. The keys are the stops; prise them out to remove the drawer.
8. Tap the clip into the frame under the shell.

To stack, set the module on the lower one 33 mm too far forward and slide it back until it clicks. The clip's ring is meant to release it.

## Roof and handle

One set per tower. Print `roof`, `handle` and one extra `clip`; buy two M6 x 40 mm button-head screws (head no taller than 3.5 mm).

- **roof** stands on its back edge. Use a brim, and support under the hooks on the underside if your printer sags there.
- **handle** lies on its side. Four walls, 25 % infill or more. Support under the edge of the feet.

1. Drop the handle's three feet into the middle row of squares.
2. Drive the two screws up through the roof from below. They cut their own thread in the handle.
3. Tap the clip into the frame under the roof.
4. Set the roof on the top module 33 mm too far forward and slide it back until it clicks, like a module.

Without the handle the roof is a tray for standard Gridfinity bins, 3 x 3 squares.

### Carrying

Print the roof, the handle and every shell in the tower with four walls if you want to carry it: the 3 mm walls then print solid, which is what the strength study assumed. Keep the whole tower under 5 kg until you have tried it, and make the first lifts low over something soft. Turn every knob to locked, and pull up on each module to check its clip has clicked.

The study (linear, solid plastic, 20 MPa allowed across the layers) gives at a steady 10 kg lift: roof 6.6 MPa, shell 7.4 MPa, and the shell's mouth bulging 1.1 mm. It does not cover jerks, drops, wear, the screws' grip in the plastic, or the clips.

## Parts matched to the maker's newest prototypes (Kickstarter section 6.2)

| Part | Maker | This model |
| --- | --- | --- |
| Runner | 143.70 x 27.37 mm | 143.4 x 27.2 mm |
| Spring | 37.50 x 47.99 mm | 37.3 x 46.7 mm |
| Knob disc, oval | 35.75, 43.96 mm | 35.75, 43.96 mm |
| Grip slot | about 22.8 x 7.9 mm | 22.8 x 7.9 mm |
| Clip | 81.30 mm wide | 81.8 mm wide |

All parts changed together on this revision. Do not mix them with parts printed from earlier files.
