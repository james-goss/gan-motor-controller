# Power board (single axis)

KiCad 10 schematic for the rev A GaN power board. Spec: the requirements spec doc and plan v0.4.

| Sheet | File | Refs |
|---|---|---|
| Root (sheet map, PWM bus fan-out) | `power-board.kicad_sch` | |
| Board-to-board connector (2x20 ribbon, mounting holes) | `board-to-board.kicad_sch` | 8xx |
| Half-bridge x3 (phases U, V, W) | `half-bridge.kicad_sch` | 1xx, 2xx, 3xx |
| Current sensing and motor output (A3) | `current-sense.kicad_sch` | 6xx |
| Protections (overcurrent latch, gate enable, temperature) | `protections.kicad_sch` | 7xx |
| Power input and DC bus | `dc-bus.kicad_sch` | 4xx |
| Aux supplies (+5V buck, +3V3 LDO) | `aux-supplies.kicad_sch` | 5xx |

- Every BOM part carries `LCSC` and `MPN` fields (JLC assembly).
- Passives are 0402 unless voltage, value or power needs more. Each sheet's notes list its exceptions.
- ERC is clean apart from library-table warnings that come from running `kicad-cli` without global libraries.
- Project symbols live in `lib/gan_power.kicad_sym`.

## Still to do before layout

- Draw footprints: LMG2100 (`gan_power:TI_VQFN-17_RAR0017A`) and the input inductor (`gan_power:L_TDK_B82559A`).
- Check the B0505S-1WR3 pinout against the Mornsun datasheet. Its footprint is a 1x4 2.54 mm header placeholder.
- Check that the buck inductor (SLO0630H, 7.1 x 6.6 mm) fits the generic 7.3 mm footprint.
- The LM5164 ripple-injection values (R504, C505, C506) are first guesses to confirm on the bench.
- AMC1306M05 showed no LCSC stock on 13 Dec 2026.

`scripts/schgen/` drafted the layout. Once you edit in KiCad, the KiCad files are the source of truth.
