# Fit study: 50 x 50 mm rounded square (rev B)

Goal: show that every part fits on a 50 x 50 mm board with R5 corners, 6 layers, parts on both sides.
Placement only: no schematic, no nets, no routing. Board centre = motor shaft axis (encoder on the bottom, dead centre).

Rev A (45 mm round) is in the git history (commit 4ce8b90): too tight, 36 courtyard overlaps.

| File | What it is |
|---|---|
| `board.json` | Outline: 50 mm square, 5 mm corner radius |
| `placement.json` | Every part: footprint, side (F top, B bottom, FB through-hole), x/y from the board centre (mm, y down), rotation, real KiCad courtyard size, height |
| `zones.json` | Bottom thermal patches (bare copper onto the actuator), one per bridge, and the encoder keep-out |
| `fit-study.kicad_pcb` | The board in KiCad |
| `renders/` | KiCad 3D renders and fab + courtyard SVGs per side |
| `fit-model.png` | Rev A only (old geometry model) |

Layout (top view, y down):
- Top band: FPGA in the middle; USB-C opening out of the left edge, with ESD, 1V8 LDO, 5 V OR, clock and slow ADC beside it;
  supply leads (right edge), TVS, DC-link shunt and input caps on the right. Bottom: FPGA decoupling under the BGA,
  CH347F + crystal under the USB corner, bucks under the power input.
- Middle band: phase ADC, reference, flash on top; AS5047P encoder on the bottom, on the axis; TC2030 JTAG and CAN on the left.
- Bottom band: the three half-bridges side by side (W, V, U), all laid out the same: GaN, logic pins up toward the FPGA,
  hot-loop and bulk caps below it, shunt and phase lead on its right, lead at the bottom edge. Thermal patch under each.
- M2 holes: both top corners, and both sides just above the bridges.

Rebuild:

```
python3 scripts/fitstudy/place_50sq.py
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 scripts/fitstudy/build_kicad.py
kicad-cli pcb drc --severity-all hardware/fit-study/fit-study.kicad_pcb
```

DRC: no courtyard overlaps, nothing over the edge. Three expected "items not allowed": the encoder U30 and its caps
C30/C31 sit inside the encoder keep-out, which KiCad cannot exempt them from. Clearance, drill and mask errors are from
the netless placement and are ignored.
