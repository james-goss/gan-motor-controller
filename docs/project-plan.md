# Project plan: GaN BLDC/PMSM controller with FPGA FOC

Draft v0.4, 10 Dec 2026. Prices are DigiKey AU, ex GST, checked 10 Dec 2026 unless marked **(guess)**. Decisions behind this version: [architecture design note](design-notes/2026-12-10-architecture.md).

**What changed from v0.3:** DE10-Lite → Spartan-7/Artix-7; 24 V → 48 V max; 20 kHz → 200 kHz; INA241 + onboard ADC → isolated sigma-delta modulators; single board → control board + modular power board, dual-axis target; ceramic-only bus with brake chopper; isolated CAN and USB-C added. Budget and milestones redone.

## 1. Goal

One standout resume project that feels like a polished product: a compact **dual-axis GaN motor drive** with FOC running in FPGA fabric, isolated USB-C and CAN, and a config GUI. The FOC core time-shares one pipeline across up to 4 axes; axes 3 and 4 are shown against the HIL motor model. Finished beats ambitious.

## 2. Targets

| Item | Target | Why |
|---|---|---|
| Bus voltage | **48 V max** | 100 V GaN parts leave headroom for spikes and regen |
| Phase current | **~20 A** per phase (confirm RMS vs peak) | A real drive |
| PWM frequency | **200 kHz** | Shows off GaN; allows an all-ceramic bus |
| Current loop rate | 20 to 50 kHz **(guess, decide in sim)** | Loop rate doesn't need to match PWM at 200 kHz |
| Axes | 2 on hardware, 4 in the FOC core | Parallel FOC without the thermal cost of 4 stages |
| Field weakening | Yes, after basic current control is solid | |
| Position sensor | Magnetic encoder (AS5047P) first, sensorless later (stretch) | Easier to debug |

**Honest note:** at 48 V and 200 kHz, GaN earns its place: small magnetics and ceramic-only bus. The cost is about 1 W extra per axis versus 100 kHz.

## 3. System architecture

```
                 isolated                      digital-only connector
 USB-C -- FT2232H ==|== JTAG/UART --+
                                     |
 CAN ---- ISO1042 ==|== CTU CAN FD --+-- Spartan-7 FPGA --- PWM ----------> Power board (per axis)
                                     |   FOC x4 (time-shared)               3x LMG2100R044
                          SPI flash -+   sinc filters  <--- clk + bitstreams-- AMC1306 sigma-delta
                         (golden +   |   brake, protection                   shunts, TVS
                          update)    +   UART regs / GUI                     
```

- **Control board:** FPGA, config flash, USB-C, CAN, power for logic.
- **Power board:** half-bridges, shunts, sigma-delta modulators, gate supplies, bus caps. One per axis (or one dual board).
- Only digital signals cross between boards, so 200 kHz switching noise stays on the power board.

## 4. FPGA

### Recommendation: AMD Spartan-7 (Artix-7 as alternative)

- Recognisable on a resume; Vivado is industry standard; DSP slices fit Clarke/Park/PI.
- One FOC axis is roughly 10 to 20 DSP slices **(guess)**. A mid Spartan-7 has ~120, so 4 axes fit easily, and a time-shared pipeline uses far less.
- For the board: Spartan-7 in a 1 mm pitch BGA on a 4-layer board. Watch power-up sequencing and configuration circuitry.
- Dev board for M1 to M4: **Digilent Arty S7** (or Arty A7).
- Fallback if avoiding BGA or wanting native Mac tools: Lattice ECP5 (open toolchain), at some resume cost.

### Modules (each its own HDL file + testbench)

1. **PWM generator:** centre-aligned, 3 phases per axis, dead time, fault input that kills all gates instantly. At 200 kHz you need a fast clock for resolution: e.g. 200 MHz up/down gives 500 steps; consider fine-delay tricks later.
2. **Sigma-delta sinc filters:** sinc3 decimation per channel, synchronised to PWM.
3. **Encoder reader:** AS5047P over SPI.
4. **Clarke and Park:** sine LUT in block RAM.
5. **PI controllers** for Id and Iq with clamping and anti-windup; field weakening later.
6. **SVPWM:** min/max injection.
7. **Time-shared FOC pipeline:** one pipeline, per-axis state in BRAM, round-robin.
8. **Protection:** overcurrent, over/under voltage, overtemperature, encoder timeout. Any fault latches PWM off.
9. **Brake chopper:** hysteresis on bus voltage (e.g. on 54 V, off 52 V) **(guess, set in testing)** plus regen current limit.
10. **CAN:** CTU CAN FD core. Simple protocol first (like ODrive CAN Simple), CANopen CiA 402 later.
11. **UART register interface:** targets, gains, live data to the GUI, save-to-flash.
12. **Firmware update:** GUI sends bitstream over UART → FPGA writes SPI flash; golden image via Xilinx MultiBoot.

### Fixed point

- Signed 16-bit Q1.15 for currents, voltages, sin/cos; 32-bit PI accumulators.
- Build a fixed-point Python model first and compare HDL outputs bit for bit.

### Tools

- Vivado on a small x86 Linux box (used mini PC, 16 GB+ RAM, ~AUD $200 to $300 **(guess)**), used from the Apple Silicon Mac with VS Code Remote / SSH.
- Simulate on the Mac with Icarus Verilog or Verilator + cocotb.
- openFPGALoader runs natively on macOS for flashing.

## 5. Power stage

### TI LMG2100R044 (×3 per axis), EPC23102 fallback

Integrated half-bridges: two 100 V GaN FETs + driver + bootstrap.

| | **TI LMG2100R044** | **TI LMG2100R026** | **EPC EPC23102** |
|---|---|---|---|
| Max voltage | 100 V | 100 V | 100 V FETs, **80 V max supply** |
| On-resistance | 4.4 mΩ | 2.6 mΩ | 6.6 mΩ |
| Current | 35 A | 53 A | 35 A |
| Price (qty 1) | AUD $13.84 | AUD $19.52 | AUD $13.37 |
| **DigiKey AU stock** | **0**, 2,500 due 25 Jan 2027 | **0**, due 22 Mar 2027 | **~16,800 in stock** |
| Package | 5.5 × 4.5 mm QFN | 7 × 4.5 mm QFN | 3.5 × 5 mm QFN |
| Reference design | BOOSTXL-LMG2100-MD | Same family | EPC9176 / EPC9194 |

- At 48 V, the EPC23102's 80 V supply limit gets tighter; LMG2100R044 is preferred.
- Check stock when board layout starts. Footprints differ, so pick before layout.
- Not iron-solderable; use stencil + hot plate or PCBA.
- LMG3100 (single FET) and LMG5200 (older, 80 V/10 A) not recommended; see v0.3 history for the comparison.

### Losses (48 V, 20 A RMS) **(guess, rough)**

| | 200 kHz | 100 kHz |
|---|---|---|
| Conduction per phase (~6.5 mΩ hot) | ~2.5 W | ~2.5 W |
| Switching per phase | ~0.5 to 1 W | ~0.25 to 0.5 W |
| **Per axis** | **~10 W** | **~9 W** |
| **Dual-axis board** | **~20 W** | **~18 W** |

Halve if 20 A is peak. Plan thermal vias under the FETs and a small heatsink or baseplate. Four axes (~40 W) would need a shared aluminium baseplate and probably a fan.

### DC bus: ceramic only **(guess, check in sim)**

- Ripple ~10 A RMS; ~25 µF effective for ~1 V ripple → about 10 to 15 × 4.7 µF 100 V X7R 1210 after DC-bias derating.
- Series input inductor ~1 to 3 µH, >30 A DC without saturating.
- Damping: resistor in parallel with the inductor, near √(L/C) (~0.3 Ω for 2 µH / 25 µF). A constant-power load acts as negative resistance, so this is required.
- **TVS** across the bus for fast spikes.
- **Brake chopper:** spare GaN switch + external power resistor (tens of W during hard braking), FPGA controlled. Needed on bench PSUs; on batteries the firmware regen limit may be enough.

### Check in the datasheet before schematic

Input logic level (3.3 V OK?), separate HI/LI inputs, built-in dead time, 5 V driver supply, bootstrap at 200 kHz.

## 6. Current sensing

### Shunts + isolated sigma-delta modulators (e.g. TI AMC1306)

- Inline shunts in 2 (or 3) phases per axis, plus bus voltage.
- Modulators sit on the power board; only a clock and 1-bit streams cross to the FPGA.
- Sinc3 filters in the FPGA; sample window aligned to PWM centre.
- Shunt and modulator range sizing **(to do, check datasheet)**.

| Option | Pros | Cons |
|---|---|---|
| **Isolated sigma-delta** (pick) | Isolated, few wires, noise-immune, strong FPGA story | Needs sinc filters; latency to manage |
| INA241 + parallel ADC (v0.3) | Simple | Many analog wires; noisy on a separate board |
| Low-side shunts | Cheap | Sampling must line up with PWM |
| Hall sensors | Isolated, easy | Noisy, drift |

## 7. Interfaces

- **USB-C:** FTDI FT2232H. Channel A JTAG, channel B UART to the GUI. Isolated with a digital isolator (e.g. ISO7741) + small isolated DC-DC on the USB side. ESD protection on USB lines. No MCU for v1.
- **CAN:** isolated transceiver TI ISO1042.
- **Config GUI:** ODrive-style, USB-C, live tuning, plots, save to device, firmware update.

## 8. Milestones

| # | Milestone | Done when | Rough time **(guess)** |
|---|---|---|---|
| M0 | Repo, plan, design notes | v0.4 merged | 1 week |
| M1 | Python motor + FOC sim | Float and fixed-point FOC track an Iq step; bus LC + brake simulated | 2 to 3 weeks |
| M2 | HDL blocks in sim | Each testbench matches Python bit for bit | 3 to 4 weeks |
| M3 | FPGA hello world on Arty S7 | Clean 200 kHz centre-aligned PWM with dead time on scope | 1 week |
| M4 | FOC vs HIL model | Closed-loop FOC on Arty against the FPGA HIL motor model, then 4 time-shared axes | 2 to 3 weeks |
| M5 | GaN power stage | Learn on an eval board or build one power board; one phase into R/L load at 12 V, then 48 V; waveforms and losses measured | 2 to 4 weeks |
| M6 | Single axis spinning | Arty + one power board holds commanded current on a real motor | 2 weeks |
| M7 | Control board design | FPGA, flash, isolated USB-C and CAN; ERC/DRC pass; ordered | 4 to 6 weeks |
| M8 | **Dual-axis closed loop** | Two motors under FOC, CAN + GUI working | 2 to 3 weeks |
| M9 | Polish | Field weakening, brake, firmware update with golden image, enclosure, demo video, write-up | Ongoing |

**Why M4 before hardware:** proves the FPGA side first, so later problems are on the board.

## 9. Budget (AUD) **(mostly guesses, refine)**

| Item | Cost |
|---|---|
| Digilent Arty S7 / A7 | $200 to $350 |
| Linux build box (used mini PC) | $200 to $300 |
| Motors ×2 with encoders | $100 to $200 |
| AS5047P encoder boards ×2 | $60 to $100 |
| GaN parts, 6 per board, 2 to 3 boards | $100 to $250 |
| Sigma-delta modulators + isolators, CAN, FTDI | $100 to $200 |
| Spartan-7 + flash for control board ×2 | $100 to $200 |
| Other parts (caps, inductors, shunts, regulators, connectors) | $150 to $250 |
| PCB fab + assembly, power + control, 2 revisions | $400 to $700 |
| Brake resistor, heatsink, enclosure | $50 to $150 |
| Bench PSU 60 V, current limit (if no uni access) | $0 to $300 |
| Safety + misc | $50 to $100 |
| **Total** | **about $1,500 to $3,100** |

This is well over the v0.3 $1k cap. Ways to cut: borrow uni PSU/scope, one power board first, skip the build box and use Parallels for a while.

## 10. Safety (48 V)

- **Current-limited bench supply first,** not a battery. LiPo packs can push hundreds of amps into a short.
- **Fuse the input** and add an **e-stop** within easy reach.
- **Regen:** a ceramic-only bus has almost no energy storage, so braking spikes the voltage fast. Brake chopper + TVS before hard stops.
- 48 V is still extra-low voltage under Australian rules, but arcs, sparks on plug-in and stored energy are worse than at 24 V. Pre-charge or a soft-start on the input inductor is worth considering.
- **Clamp the motors,** wear safety glasses, keep hair and clothes clear.
- **Bring up slowly:** 5 V, 12 V, 24 V, then 48 V. Low current limit first. One phase before three, one axis before two.
- **Don't plug or unplug motors while powered.**

## 11. Open questions

1. Is 20 A RMS or peak?
2. Spartan-7 or Artix-7, and which package?
3. Brake resistor: always fitted, or connector only?
4. Uni access to a 60 V bench PSU and scope?
5. Sensorless FOC as a stretch goal?
6. Current loop rate at 200 kHz PWM.

## Sources

- [EPC23102 – DigiKey AU](https://www.digikey.com.au/en/products/detail/epc/EPC23102/21529594)
- [LMG2100R044 – DigiKey AU](https://www.digikey.com.au/en/products/detail/texas-instruments/LMG2100R044RARR/22531578)
- [LMG2100R026 – DigiKey AU](https://www.digikey.com.au/en/products/detail/texas-instruments/LMG2100R026VBNR/25811484)
- [BOOSTXL-LMG2100-MD user guide](https://www.ti.com/document-viewer/lit/html/SNOU216/GUID-8C3547F4-D4E0-4D66-B3CD-AF8B2D1863A6)
- [EPC9194 GaN motor inverter reference](https://epc-co.com/epc/products/demo-boards/epc9194)
- [LMG3100R017 – DigiKey](https://www.digikey.ie/en/products/detail/texas-instruments/LMG3100R017VBER/26251106)
- [LMG3100R044 – DigiKey AU](https://www.digikey.com.au/en/products/detail/texas-instruments/LMG3100R044VBER/25796423)
