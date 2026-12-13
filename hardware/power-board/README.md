# Power board (single axis)

KiCad 10 schematic for the rev A GaN power board. Spec: the requirements spec doc and plan v0.4.

| Sheet | File | Refs |
|---|---|---|
| Root (sheet map, PWM bus fan-out) | `power-board.kicad_sch` | |
| Board-to-board connector (2x20 ribbon, mounting holes) | `board-to-board.kicad_sch` | 8xx |
| Half-bridge x3 (phases U, V, W) | `half-bridge.kicad_sch` | 1xx, 2xx, 3xx |
| Current sensing and motor output | `current-sense.kicad_sch` | 6xx |
| Protections and monitoring (overcurrent cut-off, gate enable, temperature, bus V/I ADC) | `protections.kicad_sch` | 7xx |
| Power input and DC bus | `dc-bus.kicad_sch` | 4xx |
| Aux supplies (+5V LMR38010 buck, +3V3 LDO) | `aux-supplies.kicad_sch` | 5xx |

- Every BOM part carries `LCSC` and `MPN` fields (JLC assembly).
- Passives are 0402 unless voltage, value or power needs more. Each sheet's notes list its exceptions.
- ERC is clean apart from library-table warnings that come from running `kicad-cli` without global libraries.
- Project symbols live in `lib/gan_power.kicad_sym`, project footprints in `lib/gan_power.pretty`, their 3D models in `lib/gan_power.3dshapes`.

## Footprints and 3D models

Every part has a footprint, and every part that needs one has a 3D model. Most use KiCad stock footprints and models. These four are project footprints, made by `scripts/fpgen/gen_footprints.py`:

| Part | Footprint | Source | 3D model |
|---|---|---|---|
| LMG2100R044 (U101/201/301) | `TI_VQFN-17_RAR0017B` | TI land pattern, drawing 4229681/B (datasheet p.27), with the optional 0.2 mm thermal vias | LCSC C22453052 STEP |
| SLO0630H inductor (L501) | `L_Sunltech_SLO0630H` | Sunltech datasheet land pattern (7.5 / 3.6 / 3.0 mm). Replaces the generic 7.3 mm footprint, which did not match | LCSC C207844 STEP |
| XT60PW-M (J401) | `AMASS_XT60PW-M_1x02_P7.20mm_Horizontal` | KiCad stock copy | LCSC C98732 STEP (KiCad does not ship one) |
| LMR38010 (U501) | `TI_SO-PowerPAD-8_ThermalVias` | KiCad stock copy | Stock `TI_SO-PowerPAD-8.step` (the stock footprint points at a file that does not exist) |

The LCSC models were downloaded with [easyeda2kicad](https://github.com/uPesy/easyeda2kicad.py) and live in `lib/gan_power.3dshapes`. The script's header lists the commands to fetch them again. Each one was checked against its pads in a 3D render.

No 3D model, on purpose: test pads (TPxxx), mounting holes (H801-H804) and net ties (NT101/201/301). They are bare copper or holes.

Notes:
- J601 (KF128-5.08-3P) uses the Phoenix MKDS 1,5 5.08 mm footprint and model. Pitch and holes match. The body shape differs a little.
- LMG2100 thermal vias are 0.2 mm drill, as TI draws them. On a 2-layer JLC board that may cost extra (their standard minimum is 0.3 mm). Tent or plug them.

## Still to do before layout

- The overcurrent cut-off does not latch by itself: the FPGA must drop GATE_EN_IN when it sees FAULT_n low.
- AMC3306M05 (U601, U611): LCSC had about 4 on 13 Dec 2026 and DigiKey about 3,500. Buy elsewhere and consign to JLC, or wait for an LCSC restock.
- Bus overvoltage is only read by the ADS1115 (about 1 to 3 ms per reading). A fast hardware trip is still an open decision.
- Layout: keep D401 close to U501 and the bridges, and put NT101/201/301 away from the hot-loop PGND copper.

`scripts/schgen/` drafted the layout. Once you edit in KiCad, the KiCad files are the source of truth.
