# Fit study: 45 mm round board (rev A)

Goal: show that every rev A part fits on a 45 mm round, 6-layer board, parts on both sides.
Placement only: no schematic, no nets, no routing.

| File | What it is |
|---|---|
| `placement.json` | Every part: footprint, side (F top, B bottom, FB through-hole), x/y from the board centre (mm, y down), rotation, courtyard size, height |
| `zones.json` | Bottom thermal patches (bare copper onto the actuator) and the encoder keep-out |
| `fit-model.png` | 2D plot from the geometry model (`scripts/fitstudy/check.py`) |
| `fit-study.kicad_pcb` | The board in KiCad, built by `scripts/fitstudy/build_kicad.py` |
| `renders/` | KiCad 2D and 3D renders |

Rebuild:

```
python3 scripts/fitstudy/check.py            # USEJSON=1 to check placement.json
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 scripts/fitstudy/build_kicad.py
```
