# Design note: one round board, 14 Dec 2026

## Decision

Rev A becomes **one thin, round 6-layer board, 45 mm across or smaller,** carrying the FPGA, three GaN half-bridges and an AS5047P encoder at the bottom centre. Parts go on both sides. 24 V, 20 A peak. This replaces the v0.4 split of one FPGA control board plus up to four 47 x 47 mm power boards.

## Why

The point of GaN is a flat, small drive: fast switching means small caps and magnetics. A stack of an FPGA board over several power boards threw that away. One board per motor keeps the drive flat and makes it look like a finished product.

## What carries over

| Area | Kept |
|---|---|
| GaN | 3 x LMG2100R044, EPC23102 fallback |
| Sourcing | LCSC parts, JLC assembly |
| Budget | Under AUD $1k for boards + components |
| Ratings | 24 V bus, parts rated for 48 V or more |
| PWM | 200 kHz, 50 to 200 kHz settable |
| Current sensing | Inline shunts + INA241A2 + ADS7853 + REF3030 |
| Regen | No brake chopper: bus TVS, FPGA braking limit, FPGA overvoltage cut-off |
| FPGA family | AMD 7-series with Vivado |
| Scope | Sensorless out of scope; IMU a possible later add-on |

## What changes

| v0.4 | Now |
|---|---|
| Control board + power board(s) | One board |
| Board-to-board connector, digital-only link | None; one ground plane |
| 4 layers, parts on the top only | 6 layers, parts on both sides |
| 100 x 100 mm + 47 x 47 mm squares | Round, 45 mm or smaller |
| XC7A35T-2FGG484I (23 mm BGA) | XC7S25-1CSGA225I (13 mm BGA, 0.8 mm pitch) |
| Isolated USB-C with FT2232H | Non-isolated USB-C with CH347F (flashing, UART, logic power) + pogo-pin JTAG pads |
| Isolated CAN | Open (likely dropped for space) |
| 48 V / 20 A RMS (v0.4) | 24 V, 20 A peak |
| Encoder on a header | AS5047P on the board, bottom centre |
| XT60, screw terminal, 100 µF electrolytic | Soldered leads on rim pads (VBUS/GND to an XT30, U/V/W to the motor), ceramics only on the board |
| Dual-axis target | One axis per board |

## Trade-offs

- **Noise:** the FPGA now sits next to the switching nodes. The board split used to keep the 200 kHz edges away from the logic. Now the stackup, ground planes and placement have to do it. A 6-layer board with solid inner grounds helps **(guess, standard practice)**.
- **Respins:** a GaN layout mistake now means respinning the FPGA too. Each revision costs more (6 layers, two-sided BGA assembly).
- **Heat:** about 3 W at 10 A **(guess)** in a small area, close to the FPGA.
- **FPGA size:** the 23 mm FGG484 does not fit, so the FPGA moves to a 13 mm, 0.8 mm-pitch BGA. Harder to fan out, which 6 layers make up for.
- **Encoder:** 20 A traces make stray magnetic fields, so the power parts sit on the rim and the centre stays quiet.
- **USB not isolated:** saves room; the PC ground joins the motor ground while USB is in.
- **Thickness:** the XT60, the screw terminal and the 100 µF electrolytic from v0.4 are all too tall, so power goes through soldered leads.

## Superseded work

Kept for reference, not continued:

- `hw/power-board-47mm` branch: 47 x 47 mm power board schematic and placement. The half-bridge, current-sense and protection sheets can be reused in the new schematic.
- PR #2: 3D mock-up of the modular stack.
- The [10 Dec architecture note](2026-12-10-architecture.md): its board split, 48 V/20 A targets, sigma-delta sensing and brake chopper are all replaced.

## Open

See section 14 of the [project plan](../project-plan.md).
