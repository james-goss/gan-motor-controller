# Design note: architecture decisions, 10 Dec 2026

> **Superseded 14 Dec 2026** by [one round board](2026-12-14-single-round-board.md). Kept as a record.

From a voice discussion. These change several targets in [project plan v0.3](../project-plan.md). The plan has not been updated yet; see "Conflicts with plan v0.3" below.

## Goal

One standout resume project that feels like a polished product, not a prototype. Finished beats ambitious.

## Decisions

| Area | Decision | Why |
|---|---|---|
| FPGA | One AMD Spartan-7 (or Artix-7), Vivado | Known brand, strong on a resume, DSP slices suit FOC. Dev board to start: Digilent Arty S7 / A7 |
| Axes | **Dual-axis board** as the target. FOC core written to time-share one pipeline across up to 4 axes; axes 3 and 4 shown on the HIL motor model | Shows parallel FOC on real motors without the thermal cost of 4 stages |
| Board split | One FPGA control board + separate power stage board(s) | GaN layout may need respins without scrapping the FPGA board. Only digital signals cross the connector |
| GaN | TI **LMG2100R044** half-bridges, 3 per axis | 100 V rating gives headroom on 48 V |
| Bus voltage | **48 V max** | |
| Phase current | **~20 A** per phase | |
| PWM frequency | **200 kHz** | Shows off GaN; allows an all-ceramic bus |
| Current sensing | Shunts + isolated sigma-delta modulators (e.g. TI AMC1306) on the power board; sinc decimation filters in the FPGA | Only a clock and a bit stream cross to the control board; good FPGA skill to show |
| DC bus | **Ceramics only** (no electrolytics), plus a series inductor on the DC input | See "DC bus" below |
| Braking | Brake chopper output: spare GaN switch + external resistor, FPGA hysteresis control (e.g. on 54 V, off 52 V). TVS as fast backup. Firmware regen-current limit as well | Ceramic-only bus has little energy storage; bench PSUs can't absorb regen. ODrive Pro skips a brake and relies on a regen limit, which works on batteries only |
| CAN | Open-source **CTU CAN FD** core + isolated transceiver (TI **ISO1042**). Simple protocol first (like ODrive CAN Simple), CANopen CiA 402 later | Isolation stops ground bounce at 20 A from corrupting the bus or damaging other nodes |
| USB-C | **FTDI FT2232H**: channel A JTAG, channel B UART to the config GUI. Isolated with a digital isolator (e.g. ISO7741) + small isolated DC-DC. ESD protection on USB lines | One cable for programming, tuning and saving settings. No MCU needed for v1 |
| Firmware update | GUI sends the bitstream over UART; FPGA writes SPI config flash; golden fallback image via Xilinx MultiBoot. JTAG/openFPGALoader as backup | Polished, can't brick the board |
| Tooling | Vivado on a small x86 Linux box (used mini PC, 16 GB+), used remotely from the Apple Silicon Mac (VS Code Remote / SSH). openFPGALoader runs natively on macOS | Vivado doesn't run natively on macOS; emulated VM is slow |

## Losses (48 V, 20 A RMS per phase) **(guess, rough)**

| | 200 kHz | 100 kHz |
|---|---|---|
| Conduction per phase (~6.5 mΩ hot) | ~2.5 W | ~2.5 W |
| Switching per phase | ~0.5 to 1 W | ~0.25 to 0.5 W |
| Per axis (3 phases) | **~10 W** | **~9 W** |
| Dual-axis board | **~20 W** | **~18 W** |

Conduction dominates. 200 kHz costs about 1 W per axis. If 20 A is peak rather than RMS, roughly halve these. Four axes (~40 W) would need a shared aluminium baseplate and probably a fan, which is why dual-axis is the target.

## DC bus (ceramic only) **(guess, check in sim)**

- Ripple current ~half phase current, ~10 A RMS.
- ~25 µF effective for ~1 V ripple at 200 kHz → roughly 10 to 15 × 4.7 µF 100 V X7R 1210 after DC-bias derating.
- Series input inductor ~1 to 3 µH, rated >30 A DC without saturating. LC resonance well below 200 kHz, well above current-loop bandwidth.
- Damping without electrolytics: resistor in parallel with the inductor, near √(L/C) (~0.3 Ω for 2 µH / 25 µF). Constant-power load acts as negative resistance, so damping is required.
- Supply disconnect dumps inductor current into the bus: another reason for the TVS and brake.

## Conflicts with plan v0.3

| Plan v0.3 | Now |
|---|---|
| DE10-Lite (MAX 10), Quartus | Spartan-7 / Artix-7, Vivado |
| 24 V nominal, 36 V max | 48 V max |
| 10 A continuous, 20 A peak | ~20 A |
| 20 kHz PWM, 50 to 100 kHz later | 200 kHz |
| INA241 inline amps into the onboard MAX 10 ADC | Isolated sigma-delta modulators, sinc filters in FPGA |
| Single 3-phase board | Control board + modular power board, dual-axis target |
| Bulk caps + TVS | Ceramic-only bus, input inductor, brake chopper + TVS |

The AUD $1k budget and the safety section in v0.3 should be revisited for 48 V.

## Still open

1. Confirm 20 A is RMS or peak.
2. Spartan-7 vs Artix-7, and package (BGA pitch for a 4-layer board).
3. Brake resistor onboard connector only, or always fitted?
4. Update the project plan to v0.4 with the above.
