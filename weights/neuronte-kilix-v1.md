# neuronte-kilix-v1

Kilix, the orange fire-kitten of Legend of Kilix, as 40 colour pictures in
one RGBA file (version 9; see `src/rgba.c`). Ten poses for each of four
facings; every frame of the game's 128-frame player atlas is one of these
poses moved up or down by a pixel at 64 px.

| | |
|---|---|
| File | `neuronte-kilix-v1.nrt`, 1,503,436 bytes, sha256 `85f1605d9d7109d0949ca667b088b742e6a3c6d411b894c2fbb9fd01dde725f8` |
| Form | grid 48 x 48 x 8 per picture (half floats), 8 octaves, two hidden layers of 64 |
| Parameters | 744,452 |
| Scalars | U+F0000 + 10 x facing + pose |
| Facings | 0 down, 1 left, 2 right, 3 up |
| Poses | 0 idle, 1 walk_a, 2 walk_b, 3 butt_anticipation, 4 rifle_fire, 5 hurt, 6 item_raise, 7 butt_contact, 8 fall, 9 ember |
| Cell | square; the picture sits where Legend of Kilix's fit puts it in a 64 px frame with y offset 0 (feet at row 60 of 64) |

## Where the pictures come from

The 40 poses are cut by figure from Legend of Kilix
(github.com/itsmygithubacct/legend-of-kilix, commit 7370e1f):
`assets/graphics/models/kilix-model-sheet.png`,
`assets/graphics/source/characters/kilix-actions.png` and
`kilix-combat-defeat.png`, by `tools/build_pack.py` of the killinx asset
pack (github.com/itsmygithubacct/killinx, commit d1d9ae0). Each connected piece of art goes to
the grid cell that holds its centre. The game's own even-grid cut clips 19
of the 40 poses. Those assets are published under CC BY-NC-SA 4.0. Their
copyright holder, who also holds Neuronte's, released the Kilix art used
here under MIT on 2026-11-24, so this file is MIT like every other file
in this tree.

## Training

`python3 train/rgba.py --data train-data --out g48-c8-h64-l8 --grid 48 --channels 8 --hidden 64 --octaves 8 --steps 100000 --batch 65536 --lr 0.01 --seed 1`

The command ran on one RTX A5000 rental (Vast.ai, best of three datacenter
machines) and took 1387 s. The training inputs are
killinx `tools/make_targets.py`'s `train-data/`. `neuronte-kilix-v1.scores.json` is the run's own record.
A sweep of ten runs (grid 24 to 48, 8 or 16 channels, hidden 64 or 128,
30,000 or 100,000 steps) chose this one: it has the same speed as the
smallest and is clearly better above 64 px. Steps beyond 30,000 changed
little.

## Scores

Mean absolute error, 0 to 255, over the figure (pixels where either image
has alpha), composited on a dark and a light ground, against the pose
area-sampled at that size; all 40 pictures. The tables are the 64 px frame
that the game's fit makes from the same pose, resampled.

| | 12 px | 18 px | 24 px | 36 px | 48 px | 64 px | 96 px | 128 px |
|---|---|---|---|---|---|---|---|---|
| this file (grids as half floats) | 1.48 | 1.38 | 1.47 | 1.81 | 2.29 | 3.06 | 3.81 | 4.75 |
| 64 px table, Lanczos | 5.05 | 5.05 | 5.26 | 5.82 | 6.44 | 7.87 | 9.68 | 11.12 |
| 64 px table, bilinear | 6.47 | 6.27 | 6.15 | 6.42 | 6.90 | 7.87 | 11.58 | 13.79 |
| 64 px table, nearest | 27.40 | 23.76 | 21.52 | 17.00 | 16.19 | 7.87 | 17.42 | 16.09 |

Small cells need the automatic sampling: at 12 px, 2 x 2 samples a pixel
give about 11, and 8 x 8 give 1.5.

`make test-rgba` checks the C library against `train/rgba_ref.py` on this
file and refuses damaged copies of it.
