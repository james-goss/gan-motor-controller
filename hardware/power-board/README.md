# Power board (single axis)

KiCad 10 schematic and PCB placement for the rev A GaN power board (47 x 47 mm, 4 layers). Spec: the requirements spec doc and plan v0.4.

| Sheet | File | Refs |
|---|---|---|
| Root (sheet map, PWM bus fan-out) | `power-board.kicad_sch` | |
| Board-to-board connector (2x20 1.27 mm header, M2.5 mounting holes) | `board-to-board.kicad_sch` | 8xx |
| Half-bridge x3 (phases U, V, W) | `half-bridge.kicad_sch` | 1xx, 2xx, 3xx |
| Current sensing (INA241A2 + ADS7853 + REF3030) and motor output | `current-sense.kicad_sch` | 6xx |
| Protections and monitoring (overcurrent cut-off, gate enable, NTC temperature, bus V/I ADC) | `protections.kicad_sch` | 7xx |
| Power posts (VBUS/GND from the FPGA board) and DC bus | `dc-bus.kicad_sch` | 4xx |
| Aux supplies (+3V3 LDO; +5V comes in on J801) | `aux-supplies.kicad_sch` | 5xx |

- Every BOM part carries `LCSC` and `MPN` fields (JLC assembly).
- Passives are 0402 unless voltage, value or power needs more. Each sheet's notes list its exceptions.
- ERC is clean apart from library-table warnings that come from running `kicad-cli` without global libraries.
- Project symbols live in `lib/gan_power.kicad_sym`, project footprints in `lib/gan_power.pretty`, their 3D models in `lib/gan_power.3dshapes`.

## Footprints and 3D models

Every part has a footprint, and every part that needs one has a 3D model. Most use KiCad stock footprints and models. These are project footprints, made by `scripts/fpgen/gen_footprints.py`:

| Part | Footprint | Source | 3D model |
|---|---|---|---|
| LMG2100R044 (U101/201/301) | `TI_VQFN-17_RAR0017B` | TI land pattern, drawing 4229681/B (datasheet p.27), with the optional 0.2 mm thermal vias | LCSC C22453052 STEP |

The LCSC models were downloaded with [easyeda2kicad](https://github.com/uPesy/easyeda2kicad.py) and live in `lib/gan_power.3dshapes`. The script's header lists the commands to fetch them again. Each one was checked against its pads in a 3D render.

The SLO0630H, XT60PW-M and LMR38010 footprints stay in the library but are no longer used (47 mm board, 14 Dec 2026).

No 3D model, on purpose: test pads (TPxxx), mounting holes and power posts (H401/H402, H801-H804) and net ties (NT101/201/301). They are bare copper or holes.

Notes:
- J601 (KF128-5.08-3P) uses the Phoenix MKDS 1,5 5.08 mm footprint and model. Pitch and holes match. The body shape differs a little.
- LMG2100 thermal vias are 0.2 mm drill, as TI draws them. On a 2-layer JLC board that may cost extra (their standard minimum is 0.3 mm). Tent or plug them.

## Open items

- The overcurrent cut-off does not latch by itself: the FPGA must drop GATE_EN_IN when it sees FAULT_n low.
- INA241A2 (U601, U611): no LCSC listing found on 14 Dec 2026 (LCSC field empty). Buy from DigiKey/Mouser and consign, or use the INA241A3 that LCSC stocks if the range allows.
- J801: 2x20 1.27 mm header. The footprint is a placeholder; the LCSC part and stack height are still to pick.
- ADC input filter (22 R + 1 nF C0G) is a starting point from the ADS7853 datasheet. Check INA241 stability into it on the bench.
- Bus overvoltage is only read by the ADS1115 (about 1 to 3 ms per reading). A fast hardware trip is still an open decision.
- Layout: keep D401 close to the H401/H402 posts, and put NT101/201/301 away from the hot-loop PGND copper.

## PCB placement

`power-board.kicad_pcb` is 47 x 47 mm, 4 layers, with every part on the top side (the bottom is left bare for a heatsink). Placement only: no tracks or zones yet. `scripts/pcbgen/place.py` builds it from the schematic netlist. Renders are in `renders/`.

`scripts/schgen/` drafted the schematic. Once you edit in KiCad, the KiCad files are the source of truth.
