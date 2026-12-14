# Fit study: 50 mm round board (rev C)

Goal: show that every part fits on a 50 mm round, 6-layer board with parts on both sides, laid out tidily.
Placement only: no schematic, no nets, no routing. Board centre = motor shaft axis (AS5047P on the bottom, dead centre).

History: rev A (45 mm round, commit 4ce8b90) was too tight: 36 courtyard overlaps. Rev B (50 mm rounded square,
commit c86860d) fitted, but the board is now round. This is rev C.

| File | What it is |
|---|---|
| `board.json` | Outline: 50 mm circle |
| `placement.json` | Every part: footprint, side (F top, B bottom, FB through-hole), x/y from the board centre (mm, y down), rotation, courtyard size, height |
| `zones.json` | Bottom thermal patches (bare copper onto the actuator), one per bridge, and the encoder keep-out |
| `fit-study.kicad_pcb` | The board in KiCad, built by `scripts/fitstudy/build_kicad.py` |
| `renders/` | KiCad 3D renders and fab + courtyard SVGs per side |

Layout (top view, clock positions, 12 o'clock = FPGA):
- Three identical bridge cells, rotated copies of each other, at 3 o'clock (U), 6 o'clock (V) and 9 o'clock (W).
  Each cell: GaN with logic pins facing the centre, hot-loop caps and 2 x 10 uF 1210 bus caps toward the rim,
  1 mOhm inline shunt and the phase lead beside it, gate AND + pull-downs and INA241 underneath, bare-copper
  thermal patch underneath. Phase W's shunt and INA241 are fitted for symmetry but optional (DNP in rev A).
- 12 o'clock: FPGA, with its 22 decoupling caps in a grid under the BGA. M2 hole above it.
- 1-2 o'clock: USB-C opening outward, ESD; CH347F and crystal underneath.
- 10-11 o'clock: flash, 100 MHz clock, 1V8 LDO; 1V0 and 3V3 bucks underneath.
- 4-5 o'clock: power in. VBUS and GND leads either side of an M2 hole, TVS, DC-link shunt, 2 bus caps;
  5 V gate-drive buck, overcurrent comparator and status LEDs underneath.
- 7-8 o'clock: 5 V OR, slow ADC (ADS1115), CAN pads on the rim, M2 hole; CAN transceiver and TC2030 JTAG pads underneath.
- Centre, top: phase-current ADC (ADS7853) + reference, right above the encoder. Bottom: encoder only, 4.8 mm keep-out.
- Leads: 3.0 mm plated pads, 1.5 mm drill, for 16 AWG wire soldered in.

DRC check (14 Dec): no courtyard overlaps, nothing past the edge except the USB-C mouth (on purpose), no hole hits a part on the other side.
Expected only: U30/C30/C31 inside the encoder keep-out, netless pad clearances, 0.2 mm thermal vias under the default 0.3 mm hole rule.
Small nudges made in `placement.json` after the round50 scripts (re-running them undoes these):
- J101, J201, J301 (phase leads): 0.25 mm out and 0.25 mm sideways in each cell's own frame, same in all three cells, to clear the shunt and rim cap.
- Y1: 0.25 mm right, clear of R310.
- J3 (USB-C): 0.09 mm along the rim, clear of C109 and the FPGA. Mouth faces 316 deg, front 0.25 mm past the rim.

Rebuild:

```
python3 scripts/fitstudy/round50/chk.py scripts/fitstudy/round50/pl.json     # overlap check, no KiCad needed
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 scripts/fitstudy/build_kicad.py
```

`scripts/fitstudy/place_50sq.py` builds the superseded rev B square board.
