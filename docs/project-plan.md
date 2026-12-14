# Project plan: GaN BLDC/PMSM controller with FPGA FOC

Draft v0.5, 14 Dec 2026. Values marked **(guess)** are estimates to check against datasheets, quotes or the bench. Decisions behind this version: [single round board design note](design-notes/2026-12-14-single-round-board.md).

**What changed from v0.4:** the separate FPGA control board and GaN power boards are gone. Rev A is now **one round 6-layer board, 50 mm across,** with the FPGA, three GaN half-bridges and an AS5047P encoder on it, parts on both sides. One board drives one frameless motor in a quasi-direct-drive actuator. Other decisions made since v0.4 (LCSC parts, no brake chopper, INA241 + ADC current sensing, 24 V) are folded in.

## 1. Goal

One standout resume project that looks like a finished product: a **flat, round, single-board GaN motor drive** with FOC running in FPGA fabric, sized to sit inside a quasi-direct-drive (QDD) actuator built around a frameless brushless motor. Finished beats ambitious.

Why one round board: GaN switches fast, so the bus caps and magnetics stay small, so the whole drive can be thin. Stacking a control board over several power boards threw that away.

## 2. Targets

| Item | Target |
|---|---|
| Board | Round, **50 mm diameter** (decided 14 Dec after the fit study; 45 mm was too tight), 6 layers, parts on both sides |
| Bus voltage | **24 V nominal, 28 V max** (6S LiPo, 25.2 V full; bench supply for bring-up) |
| Phase current | **20 A peak, 10 A RMS continuous** (higher if the thermal path allows) |
| Height | **No part taller than a right-angle through-hole USB-C** (about 3.5 mm **(guess, check the chosen part)**); power leads not much taller |
| Motor | Any standard frameless brushless set in a custom QDD actuator; magnet on the rotor shaft end |
| PWM frequency | 200 kHz, 50 to 200 kHz settable |
| Current loop rate | 20 to 50 kHz **(guess, decide in sim)** |
| Encoder | AS5047P on the bottom side, dead centre, over a shaft magnet |
| Axes | 1 per board. FOC core still time-shares up to 4 axes; extra axes run on the HIL model |
| Debug | USB-C (flashing, UART, logic power) + pogo-pin JTAG pads; USB isolation is a stretch goal |
| CAN | Yes, non-isolated |
| Sensorless | Out of scope (later software project) |
| Budget | Under AUD $1k for boards + components; equipment already owned |

## 3. Board at a glance

```
            top side (faces away from motor), 50 mm round
                      hole
              .-----  FPGA  -----.         - 3 identical GaN bridge cells at 3, 6
       flash, /    (13 mm BGA)    \  USB-C   and 9 o'clock, phase lead beside each
       clock /                     \         - FPGA at 12 o'clock
            | bridge W   ADC   bridge U |    - USB-C at 1-2, power in at 4-5,
       CAN,  \           REF           /     CAN + JTAG at 7-8
       hole   \                       / VBUS/GND + hole
               '----- bridge V ------'

            bottom side (faces motor)
            - AS5047P at dead centre, 4.8 mm keep-out around it
            - bare-copper thermal patch under each bridge, onto the actuator
            - FPGA decoupling under the BGA, regulators, CH347F, CAN transceiver
            - pogo-pin JTAG pads
```

Placement comes from the fit study (14 Dec, branch `hw/fit-study`). It still moves during schematic and layout.

- **One ground, one board.** No board-to-board connector. The FPGA is now centimetres from the switching nodes, so the stackup and placement do the noise job the board split used to do.
- **Keep high current away from the centre.** 20 A in a trace makes a magnetic field that can upset the encoder. The bridges, shunts and power pads sit on the rim; the centre stays quiet **(guess on how far is far enough, check the AS5047P stray-field notes)**.
- **FPGA a little off centre.** Its under-BGA decoupling and via field go on the bottom, so it should not sit right over the encoder.

## 4. Power in and out

At 50 mm there is no room for an XT60 or a screw terminal, and both are tall. Proposal:

| Connection | Proposal | Why |
|---|---|---|
| VBUS, GND | **Open.** Leading idea (used in the fit study): two plated holes near the rim for 16 AWG silicone wire, 3.0 mm pad, 1.5 mm drill **(guess)**. See options below | Flat board, 20 A peak OK for short 16 AWG leads |
| U, V, W | Three plated holes or large pads on the rim, one beside each bridge; motor leads solder straight on | Shortest phase path, nothing tall on the board |
| Logic power | USB-C 5 V runs the FPGA and logic on its own for debug, with gates held off | Flash and debug without the bus supply |
| Gate driver 5 V | Small buck from VBUS only | No GaN switching on USB power |

- Logic rails (3.3 V, 1.8 V, 1.0 V) come from whichever of USB 5 V or the VBUS-derived 5 V is present, through an ideal-diode or Schottky OR **(guess, pick parts in the schematic)**.
- Bulk input cap: the v0.4 100 µF electrolytic is too tall. Plan on ceramics on the board plus a damping cap or RC snubber at the supply end of the leads **(guess, check ringing in sim)**.
- Reverse polarity: handled by a keyed connector on the supply side, wherever it ends up.

Options for the supply end (open):

| Option | Good | Bad |
|---|---|---|
| Leads to an XT30 pigtail | Keyed, cheap, common | Connector hangs off the actuator |
| Leads straight into the robot's harness | Nothing extra; neat in a finished actuator | Board must be unsoldered to remove |
| Pads for a carrier or backplate (pogo pins or screws) | Removable, no leads on the board | More mechanical design; contact current at 20 A peak needs care |

## 5. FPGA

### Pick: AMD Spartan-7 XC7S25-1CSGA225I

The 23 mm XC7A35T-FGG484 does not fit a 50 mm board. Small parts on LCSC:

| Option | Package | Pitch | DSP | LCSC USD | LCSC stock |
|---|---|---|---|---|---|
| **XC7S25-1CSGA225I (pick)** | 13 x 13 mm BGA-225 | 0.8 mm | 80 | about 40 to 42 | 282 (Oct page), 195 (13 Dec) |
| XC7S15-1CSGA225I | 13 x 13 mm BGA-225 | 0.8 mm | 20 | about 34 | 3 |
| XC7A35T-2CSG324I | 15 x 15 mm BGA-324 | 0.8 mm | 90 | about 59 | 131 |
| XC7A35T-1CSG324C | 15 x 15 mm BGA-324 | 0.8 mm | 90 | about 28 | 0 |

- **Why the XC7S25:** smallest Xilinx package with enough DSP for one FOC axis plus the time-shared HIL axes, in stock, and the same footprint also takes the XC7S15 and XC7S6 if stock runs out.
- **0.8 mm pitch** is the harder kind of BGA, but 6 layers give enough room to fan out 225 balls **(guess, check JLC via and pad rules for 6 layers)**.
- Skipped: the 8 x 8 mm CPGA196 (0.5 mm pitch, needs microvias) and non-Xilinx parts (ECP5, Gowin), to stay on Vivado.
- Stock moves fast. Buy the FPGA early.

### Modules (each its own HDL file + testbench)

1. **PWM:** centre-aligned, 3 phases, dead time, fault input that kills all gates at once. 200 MHz up/down counter gives 500 steps at 200 kHz.
2. **ADC interface:** ADS7853 over SPI, sample point locked to the PWM centre.
3. **Encoder reader:** AS5047P over SPI, timeout check.
4. **Clarke and Park:** sine table in block RAM.
5. **PI controllers** for Id and Iq, clamping and anti-windup; field weakening later.
6. **SVPWM:** min/max injection.
7. **Time-shared FOC pipeline:** one pipeline, per-axis state in BRAM. Axis 1 is the real motor, the rest run on the HIL model.
8. **Protection:** overcurrent, over/under voltage, overtemperature, encoder timeout. Any fault latches PWM off.
9. **Regen limit:** cap on braking current and deceleration (there is no brake chopper).
10. **CAN:** CTU CAN FD core. Simple protocol first, CANopen later.
11. **UART register interface:** targets, gains, live data to the GUI, save to flash.
12. **Firmware update:** bitstream over USB into SPI flash, golden image via MultiBoot.

### Tools

- Q1.15 fixed point, 32-bit PI accumulators. Fixed-point Python model first, HDL checked bit for bit.
- Vivado on an x86 Linux or Windows PC, used from the Mac. Icarus Verilog or Verilator + cocotb on the Mac.
- openFPGALoader (runs on macOS) flashes over the USB-C bridge.

## 6. Debug and programming

- **USB-C bridge: WCH CH347F** in place of the FT2232H. 4 x 4 mm QFN-28, USB 2.0 high speed, JTAG + UART at once, about USD 2 at LCSC (8,417 in stock). openFPGALoader lists it as a supported cable ([cable list](https://trabucayre.github.io/openFPGALoader/compatibility/cable.html)). The FT2232H is 9 to 10 mm square and needs its own EEPROM and crystal, so it is a poor fit.
  - Catch: Vivado's hardware manager does not drive a CH347 directly **(guess, there are third-party XVC bridges)**. Flashing uses openFPGALoader; live Vivado debug uses the pogo pads below.
- **Pogo-pin pads:** a Tag-Connect TC2030-style 6-pad footprint (no legs) on the bottom side.
  - **Note:** FPGAs use **JTAG**, not SWD (SWD is the ARM microcontroller debug port). The 6 pads carry JTAG: VREF, TMS, TCK, TDO, TDI, GND. A small Xilinx-compatible JTAG adapter with a pogo cable plugs in here.
- **No USB isolation in rev A** (agreed 14 Dec; isolation is a stretch goal). The CH347 is a high-speed USB part, and isolators that fast are big and costly. The PC ground joins the motor ground while USB is plugged in, so use a current-limited supply and keep the scope ground on board ground.
- **CAN:** in rev A, **non-isolated** (agreed 14 Dec). A TCAN1044-class 3.3 V transceiver in a 3 x 3 mm leadless package **(guess on part, pick an LCSC-stocked one in the schematic)**. Isolation (ISO1044 + UCC12040) would need a 10 x 10 mm isolated supply, which isn't worth the space.
  - CAN-H, CAN-L and GND go to rim pads, with a solder-jumper 120 Ω terminator.
- Test points for phases, PWM, ADC lines, rails and ground; LEDs for power, configured and fault.

## 7. Power stage

- **3 x TI LMG2100R044** (100 V, 4.4 mΩ, 5.5 x 4.5 mm QFN). In stock at LCSC (7,246 on 13 Dec, USD 5.71). EPC23102 is the fallback.
- **Losses at 24 V:** about 3 W at 10 A RMS and 200 kHz **(guess)**; bursts at 20 A peak are about 4 times that for the conduction part.
- **Cooling (agreed 14 Dec):** the board's bottom presses onto the actuator's aluminium end cap (the part that holds the stator) through a thermal pad. Heat goes from each GaN part through thermal vias to bare bottom copper under the bridges, so that patch of the bottom side stays free of parts. Pad thickness has to cover the tallest bottom-side part elsewhere, or the end cap gets a pocket for them **(guess, settle with the mock-ups)**.
- **Bus caps:** ceramic, **50 V X7R 1210, 10 µF**, 2 to 3 per bridge, about 8 in all (about 2.5 mm tall). 50 V is enough for a 28 V max supply (agreed 14 Dec). At 28 V a 50 V X7R keeps only about 35 to 50% of its value **(guess, check the maker's DC-bias curve)**, so about 8 x 10 µF gives roughly the 25 µF effective the ripple calc wanted. Rerun `calcs/dc_bus_ripple.py` with the real curve.
  - Bigger cases were considered (14 Dec). 2512 is a resistor size and rare for ceramic caps; the nearest are 1812 and 2220. Fewer, bigger caps don't save area on a 50 mm board, and each bridge wants its own small caps right at its pins to keep the switching loop tight. Large ceramic cases also crack more easily when the board flexes **(guess, common rule)**. So 1210 stays; 1812 is a fine swap if stock is short.
- **Low-profile magnetics:** the gate-driver buck and the 1.0 V core buck need inductors under the USB-C height; common 3 x 3 mm and 4 x 4 mm molded inductors fit **(guess, pick in the schematic)**.
- **Regen:** no brake chopper. On a LiPo the battery soaks up most regen; on a bench supply it can't, so the FPGA braking limit matters there. One bus TVS and an FPGA overvoltage cut-off back it up.
- **Voltage ratings for 28 V max:**

    | Part | Rating | Margin at 28 V |
    |---|---|---|
    | LMG2100R044 | 100 V | Large, so ringing is not a worry |
    | Bus caps | 50 V | OK; derating covered above |
    | Bus TVS | SMBJ30A-class: 30 V stand-off, about 48 V clamp **(guess, check the datasheet)** | Clamps below the 50 V caps |
    | INA241A3 | -5 to 110 V common mode | Large |
    | Gate-driver buck (VBUS to 5 V) | 60 V input class **(pick in the schematic)** | Survives anything up to the TVS clamp |
    | VBUS divider to the ADS1115 | Scaled for about 35 V full scale **(guess)** | Reads past the overvoltage trip |

- **Trip points (guess):** overvoltage about 30 V; undervoltage about 19.8 V (3.3 V per cell, protects the LiPo).
- **Overcurrent:** comparator on a DC-link shunt pulls gate enable low in hardware; the FPGA latches it.
- **Slow monitoring:** bus voltage, bus current and an NTC on a small I2C ADC (ADS1115), as on the 47 mm board.
- **Assembly:** JLC assembles both sides, including the BGA and the GaN parts (X-ray). Two-sided assembly costs more **(guess on how much)**.

## 8. Current sensing

**Inline phase shunts + INA241A3 + ADS7853 + REF3030** (picked 14 Dec; A3 with 1 mΩ shunts agreed 14 Dec, all from LCSC).

- 1 mΩ shunts in phases U and V. INA241A3 (gain 50) on a 3.0 V reference gives about ±30 A range, so 20 A peak sits at about two thirds of full scale.
- ADS7853 samples both phases at once; the FPGA sets the sample point.
- Shunt loss: 0.1 W at 10 A, 0.4 W during a 20 A burst. Pick a low-profile shunt (2512 or 2010, under 1 mm) **(check pulse rating)**.
- INA241A3 is stocked at LCSC (about 6,300 on 13 Dec), so the LCSC-only rule holds.

## 9. Encoder

**AS5047P** (14-bit, SPI, TSSOP-14). LCSC lists it at about USD 3 with 6,938 in stock (Dec page). It is the encoder ODrive-class drives use, so it is a safe pick.

Alternatives worth a look (not checked for stock yet):

| Part | Why consider | Catch |
|---|---|---|
| MagnTek MT6835 | 21-bit, SPI, cheap | Out of stock at LCSC in a 10 Dec copy |
| MPS MA732 | 3 x 3 mm QFN, much smaller footprint | Lower accuracy without calibration |
| MagnTek MT6701 | Very cheap, 14-bit | Slower, less proven in FOC drives |

Recommendation: stay with the AS5047P for rev A. Revisit only if the centre of the bottom side gets crowded (MA732) or if higher resolution is wanted later (MT6835).

**Motor and magnet:** the exact frameless motor doesn't matter (agreed 14 Dec). Common frameless sets are about 50 to 80 mm across, for example the CubeMars RI50 and RI70, so a 50 mm board suits a motor of about 50 mm OD and up (about 60 mm and up once the housing is counted **(guess)**). A motor rated about 5 to 10 A continuous suits this drive.

- The magnet sits on the end of the rotor shaft, on axis, under the board centre. Use a diametrically magnetised disc, typically 6 mm across **(check the AS5047P datasheet for size, air gap and centring tolerance)**.
- Many frameless rotors have a hollow bore, so the actuator needs a small cap or stub on the rotor to hold the magnet.
- Bottom-side parts stand up to about 3.5 mm, so the rotor and its cap must clear them everywhere except the magnet at the centre. Keep a small keep-out ring around the AS5047P free of tall parts **(guess at size, settle in the fit study)**.

## 10. Board

- **6 layers, 1.6 mm.** JLC 6-layer: 0.8 to 2.0 mm thick, 1 or 2 oz outer, 0.5 to 2 oz inner ([JLCPCB](https://jlcpcb.com/6-layer-pcb)). Stackup not chosen yet; 2 oz outer helps the current.
- **Height rule (agreed 14 Dec):** nothing taller than a **right-angle through-hole USB-C** receptacle on the rim (about 3.5 mm **(guess)**). The 1210 bus caps (about 2.5 mm) and molded inductors fit under it. Power leads may be a little taller.
- **Thickness:** not critical (14 Dec). Plan on **1.6 mm**, JLC's standard, stiffest option, which also suits a through-hole USB-C **(guess on stackup, pick at layout)**.
- **Fit study (14 Dec), branch `hw/fit-study`.** Every part placed in KiCad with its real footprint. A 45 mm circle was too tight (36 courtyard overlaps), so the board is **50 mm round** (about 1,960 mm² per side). Layout: three identical bridge cells at 3, 6 and 9 o'clock, FPGA at 12, USB-C at 1 to 2, power in at 4 to 5, CAN and JTAG at 7 to 8, the phase ADC in the middle over the encoder. Details and renders: `hardware/fit-study/README.md`.
- Previous two-board work (47 x 47 mm power board on branch `hw/power-board-47mm`, 3D stack mock-up on PR #2) is kept for reference. The half-bridge, current-sense and protection sheets can be reused.

## 11. Milestones

| # | Milestone | Done when | Rough time **(guess)** |
|---|---|---|---|
| M0 | Plan v0.5 merged | PR reviewed and merged | Days |
| M1 | Python motor + FOC sim | Float and fixed-point FOC track an Iq step | 2 to 3 weeks |
| M2 | HDL blocks in sim | Each testbench matches Python bit for bit | 3 to 4 weeks |
| M3 | Fit study | 50 mm outline with FPGA, bridges, encoder, pads and USB-C placed on both sides (done 14 Dec, branch `hw/fit-study`) | 1 week |
| M4 | Schematic | One KiCad project, ERC clean, every part on LCSC | 2 to 3 weeks |
| M5 | Layout and order | DRC clean, JLC quote under budget, ordered | 3 to 4 weeks |
| M6 | Bring-up | FPGA configures over USB; PWM with dead time on the scope; one phase into an R/L load | 2 weeks |
| M7 | Spinning | Closed-loop FOC on a motor at 24 V, 20 A peak | 2 weeks |
| M8 | Polish | GUI, firmware update, field weakening, photos and write-up | Ongoing |

## 12. Budget (AUD) **(guess, redo after the fit study)**

| Item | AUD |
|---|---|
| 6-layer PCB + JLC two-sided assembly, 2 revisions | $300 to $550 |
| XC7S25, flash, oscillator, regulators | $75 to $100 |
| 3 x LMG2100R044 + spares | $45 to $60 |
| Current sense and monitoring (INA241A3 x2, ADS7853, REF3030, ADS1115) | $25 to $45 |
| AS5047P + magnet | $10 to $20 |
| CH347F, USB-C, ESD | $5 to $10 |
| CAN transceiver (non-isolated) | $1 to $3 |
| Passives, shunts, TVS, leads + connector | $50 to $100 |
| **Total** | **about $510 to $890** |

1 USD = 1.52 AUD **(guess)**. Shipping and GST left out. One board populated per revision.

## 13. Safety

- Current-limited bench supply for all bring-up, fused supply lead, e-stop within reach.
- Bring up at 5 V (USB only), 12 V, then 24 V on a current-limited bench supply. One phase before three.
- **LiPo:** a 6S pack can deliver hundreds of amps into a short. Fuse the battery lead, and only move to the battery after the board has run on the bench supply.
- The board sits on a spinning motor: clamp the motor, strain-relieve the soldered leads, safety glasses on.
- No brake chopper, so keep the regen limit low on a bench supply.
- USB is not isolated: keep the scope ground on the board ground, not on a phase.

## 14. Open questions

Answered 14 Dec: any standard frameless motor, magnet on the shaft end; 6S LiPo, 28 V max, 50 V bus caps OK; 10 A continuous, 20 A peak; height limit = a right-angle THT USB-C; thermal pad onto the actuator; board thickness not critical (1.6 mm planned); non-isolated USB is fine (isolated is a stretch goal); CAN is in, non-isolated; INA241A3 with 1 mΩ shunts.

1. **Power leads:** decide after the actuator mock-ups. Keep them no taller than about the USB-C. Options in section 4.

## Sources

- [XC7S25-1CSGA225I at LCSC](https://www.lcsc.com/product-detail/programmable-logic-device-cplds-fpgas_amd-xilinx-xc7s25-1csga225i_C1521710.html), [XC7S15-1CSGA225I](https://www.lcsc.com/product-detail/C1551112.html), [XC7A35T-2CSG324I](https://www.lcsc.com/product-detail/C2976031.html), [XC7A35T-1CSG324C](https://www.lcsc.com/product-detail/programmable-logic-device-cplds-fpgas_amd-xilinx-xc7a35t-1csg324c_C1521717.html) (cached LCSC pages, Oct to Dec 2026)
- [AS5047P-ATSM at LCSC](https://www.lcsc.com/product-detail/C962063.html), [MT6835 at LCSC](https://www.lcsc.com/product-detail/C2932578.html)
- [CH347F at LCSC](https://www.lcsc.com/product-detail/C18221627.html), [ISO1044BDR at LCSC](https://www.lcsc.com/product-detail/C2878225.html), [UCC12040DVER at LCSC](https://www.lcsc.com/product-image/C5216535.html), [UCC12040 at TI](https://ti.com/product/UCC12040/part-details/UCC12040DVE), [openFPGALoader cable list](https://trabucayre.github.io/openFPGALoader/compatibility/cable.html)
- [JLCPCB 6-layer PCB](https://jlcpcb.com/6-layer-pcb), checked 14 Dec 2026
- LMG2100R044, INA241A3, ADS7853 prices: LCSC, checked 13 and 14 Dec 2026, see the [requirements spec](https://claude.ai/artifact/YKuTEWrg2ph4wfKLqMe1Xd) (private doc)
- [BOOSTXL-LMG2100-MD user guide](https://www.ti.com/document-viewer/lit/html/SNOU216/GUID-8C3547F4-D4E0-4D66-B3CD-AF8B2D1863A6) (half-bridge layout reference)
