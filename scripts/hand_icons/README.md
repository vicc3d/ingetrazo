# Hand-drawn icons

The source of the hand-drawn icon set from the interface proposal (#299): the
128 icons in `resources/icons/tools` (24 px, plus a `-16` version) and
`resources/icons/ui` (16 px). Running it again rebuilds those files exactly.

| File | What it does |
|---|---|
| `generate_icons.py` | The catalog: each icon's geometry (lines, faces, dots, the red click point) on a 24 and a 16 px grid. |
| `generate_by_hand_icons.py` | The sketch stroke: lines cross at the corners, like an architect's freehand sketch, and hidden or previous states become rows of dots. Adapted from the freehand sketch extension for IngeTrazo. |
| `a_mano_rejilla.py` | Fits the result to the pixel grid (crisp 2 / 1 px dots, 3 / 2 px click dot, no corner crossing at 16 px) and, with `--install`, copies it into `resources/icons`. |

## Rebuild

From the repository root:

```bash
python scripts/hand_icons/a_mano_rejilla.py --install
```

Without `--install` it only writes to `build/hand_icons/` (git-ignored), with a
`preview.html` to look at the whole set. `git diff resources/icons` then shows
what changed.

## Rules the icons follow

- Draw the geometric result, not the physical tool: no pencil, eraser or tape.
- Two inks, `#000000` and `#FF0000`, which each theme recolours.
- Red marks a single thing: where the click lands, the active face or what is
  new. `views/icons.py` (`svg_hotspot`) reads it, so each tool icon is also its
  cursor, with the hotspot on the largest red dot.
- 24 px: stroke 1.5, corners cross. 16 px: stroke 1, no crossing.
- Dotted lines stand for what is previous, hidden or virtual.

To add or change an icon, edit its entry in `generate_icons.py` (or its
override in `generate_by_hand_icons.py`) and rebuild.
