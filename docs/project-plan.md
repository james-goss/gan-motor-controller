# Project plan: GaN BLDC/PMSM controller with FPGA FOC

Draft v0.3, 10 Dec 2026. Prices are DigiKey AU, ex GST, checked 10 Dec 2026 unless marked **(guess)**.

## 1. Goal

Build a 3-phase GaN inverter board in KiCad, and run field-oriented control (FOC) on a DE10-Lite FPGA, ending with a motor spinning under closed-loop current control. Learn, document, and show it in a portfolio. Stay under AUD $1k.

## 2. Targets

| Item | Target | Why |
|---|---|---|
| Bus voltage | **24 V nominal**, design for 36 V max | Safe, cheap PSUs and motors, big headroom on 80 V parts |
| Phase current | **10 A continuous, 20 A peak** | Enough to be a real drive; easy to cool without a heatsink |
| PWM frequency | 20 kHz to start, try 50 to 100 kHz later | 20 kHz is silent and easy; higher shows off GaN |
| Current loop rate | 20 kHz (one update per PWM cycle) | Standard for FOC |
| Position sensor | Magnetic encoder first, sensorless later (stretch) | Encoder makes FOC much easier to debug |

**Why not 48 V?** 48 V works with the same parts but leaves less margin for voltage spikes and braking energy, and mistakes hurt more. Treat 48 V as a stretch goal for board rev B.

**Honest note:** at 24 V and 20 kHz, GaN gives little real benefit over silicon MOSFETs. Its value here is learning fast-switching layout and being able to push PWM frequency up later. That's still a good portfolio story.

## 3. Power stage: GaN parts

### Recommendation: TI LMG2100R044 (×3), with EPC23102 as fallback

Both are integrated half-bridges: two 100 V GaN FETs plus driver and bootstrap in one chip, one chip per phase. Either is a good choice. The real difference is AU stock and how close the reference design is to this project.

**Decision point:** you don't need these parts until board layout (M5), roughly 8 to 10 weeks away **(guess)**. Check DigiKey AU stock when M5 starts. If LMG2100R044 is in stock, use it. If not, switch to EPC23102. The footprints are different, so pick before layout, not after.

### TI LMG vs EPC, side by side

| | **TI LMG2100R044** | **TI LMG2100R026** | **EPC EPC23102** |
|---|---|---|---|
| Type | Half-bridge + driver | Half-bridge + driver | Half-bridge + driver |
| Max voltage | 100 V FETs | 100 V FETs | 100 V FETs, **80 V max supply** |
| On-resistance | 4.4 mΩ | 2.6 mΩ | 6.6 mΩ |
| Current | 35 A | 53 A | 35 A |
| Price (qty 1) | AUD $13.84 | AUD $19.52 | AUD $13.37 |
| **DigiKey AU stock** | **0**, 2,500 due 25 Jan 2027 | **0**, due 22 Mar 2027 | **~16,800 in stock** |
| Package | 5.5 × 4.5 mm QFN | 7 × 4.5 mm QFN | 3.5 × 5 mm QFN |
| Motor reference design | **BOOSTXL-LMG2100-MD**: 3-phase, 12 to 60 V, open design files | Same family | EPC9176 / EPC9194: 3-phase, open design files |

### What it means for you

- **Voltage and current:** all three are more than enough for 24 V and 20 A peak. The 80 V limit on EPC23102 only matters if you go to 48 V, and even then it's OK with good layout.
- **Losses:** TI's lower on-resistance means less heat, but at 10 A the difference is under 0.3 W per phase **(guess, from I²R)**. Not a big deal at this size.
- **Soldering:** both are fine-pitch, no-lead packages. Neither is iron-solderable. The TI parts are a bit bigger, so slightly more forgiving with a stencil and hot plate. Use PCBA if you can.
- **Reference design:** this is TI's strongest point. BOOSTXL-LMG2100-MD is almost exactly this project (3-phase GaN motor inverter, 48 V, shunt current sensing), and you can copy its layout ideas for free. The board itself costs about £287 (~AUD $580, **guess** on exchange rate), so read the files, don't buy it.
- **Stock risk:** TI's dates could slip (26-week factory lead time). EPC is in stock now.

### Why not LMG3100 (R017 or R044)?

LMG3100 is a **single** GaN FET with its driver, not a half-bridge. You'd need 6 chips instead of 3.

| | LMG2100R044 (×3) | LMG3100R017 (×6) |
|---|---|---|
| On-resistance | 4.4 mΩ | 1.7 mΩ |
| Current | 35 A | 126 A |
| AU stock | 0, due 25 Jan 2027 | **Not stocked**, 39-week factory lead time |
| Price | AUD $13.84 each, ~$42 total | No AU qty-1 price; ~€9.23 each at 2,500 **(guess: AUD $20+ each at qty 1)** |
| Extra parts | Bootstrap built in | Each high side needs its own bootstrap and a level shift or isolator for the gate signal **(check datasheet)** |
| Heat saved at 10 A | | ~0.3 W per phase **(guess, I²R)** |
| Heat saved at 20 A | | ~1.1 W per phase **(guess, I²R)** |

**Verdict:** LMG3100R017 is built for 50 to 100 A drives. At 10 to 20 A its lower resistance saves about 1 W at most, and you pay for it with twice the chips, extra high-side circuitry, a harder layout and a part you can't buy in AU right now. Stick with LMG2100R044. The **LMG3100R044** (AUD $13.68, 1,541 in stock) has the same drawbacks.

### Why not LMG5200?

- Older 80 V, 10 A half-bridge. 0 in stock (UK DigiKey expects stock 16 Dec 2026). Lower current and higher resistance, so it's a weaker pick for a new design.

### Discrete option (not recommended for rev A)

EPC2218 FETs (AUD $12.32, in stock) + TI LMG1210 driver (AUD $11.08, **0 in stock** until Jan 2027). Teaches the most about gate drive, but the layout is unforgiving. Maybe for rev B.

### Check in the datasheet before schematic

Input logic level (3.3 V from the FPGA OK?), separate high/low inputs vs one PWM input, built-in dead time, and the 5 V driver supply.

## 4. Current sensing

### Recommendation: inline phase shunts + TI INA241

- Shunt resistor in series with 2 of the 3 motor phases (third is calculated, since Ia + Ib + Ic = 0). Add the third later if you have a spare channel.
- INA241: bidirectional, survives the full PWM swing (−5 to 110 V), and is built to reject PWM edges. **AUD $6.22, 2,389 in stock.**
- Example sizing **(guess, check with datasheet)**: 2 mΩ shunt, gain 50 (INA241A3) → ±20 A = ±2 V around a mid-supply reference. Shunt loses 0.2 W at 10 A.

### Options compared

| Option | Pros | Cons |
|---|---|---|
| **Inline phase shunts** (pick) | Measures current all the time; sampling timing is simple | Needs a high-voltage-tolerant amp like INA241 |
| Low-side shunts | Cheap amps | Only valid while low FET is on; sampling has to line up with PWM |
| Single DC-link shunt | One amp | Needs phase reconstruction tricks; hard to debug |
| Hall sensor ICs | Isolated, easy | Noisier, larger, offset drift |

### Getting it into the FPGA

- DE10-Lite has 6 analog inputs on the Arduino header: 12-bit, 1 MSPS **total** shared across channels, 0 to 5 V input (onboard divider and buffer).
- Plan: 2 phase currents + bus voltage + 1 spare. At 1 MSPS that's about 1 µs between channels, which is fine at 20 kHz.
- Trigger the ADC at the centre of the PWM period, where switching noise is lowest.
- **Upgrade path:** if noise or channel skew becomes a problem, add a simultaneous-sampling SPI ADC on the power board.

## 5. FOC on the DE10-Lite (MAX 10)

### Block diagram

```
Encoder --> angle --> sin/cos LUT
                          |
ADC --> Clarke --> Park --> PI (Id, Iq) --> inverse Park --> SVPWM --> PWM + dead time --> GaN board
                                ^
                     Iq ref (torque) from UART / switches
```

### Modules (each is its own HDL file + testbench)

1. **PWM generator:** centre-aligned, 3 phases, dead time, fault input that turns all FETs off instantly. At 50 MHz, a 20 kHz up/down counter gives 1250 steps (about 10-bit). Use a PLL to 100 MHz for more.
2. **ADC sequencer:** Intel's Modular ADC IP, triggered by the PWM centre.
3. **Encoder reader:** start with whatever comes on the test motor (AS5600, I2C or analog). Move to AS5047P (SPI, fast) for real FOC.
4. **Clarke and Park transforms:** a few multiplies and adds. Use a sine lookup table in block RAM (simpler than CORDIC).
5. **PI controllers** for Id and Iq, with clamping and anti-windup.
6. **SVPWM:** min/max injection method (simple, no sector logic).
7. **Protection:** overcurrent, over/under voltage, encoder timeout. Any fault latches PWM off.
8. **UART register interface:** set targets and gains, stream data to Python for plotting. Skip Nios II at first; plain HDL is easier to reason about.

### Fixed point

- Use signed 16-bit Q1.15 for currents, voltages, sin/cos. Use 32-bit for PI accumulators.
- MAX 10 has hard 18×18 multipliers, so 16-bit maths is fast and cheap.
- Do the fixed-point version in Python first and compare HDL outputs to it bit for bit.

### Tools

- Write HDL on the Mac, simulate with **Icarus Verilog or Verilator + cocotb** (all run on Apple Silicon).
- Use Quartus on the Windows/Linux PC only for synthesis and programming.

## 6. Milestones

| # | Milestone | Done when | Rough time **(guess)** |
|---|---|---|---|
| M0 | Repo and plan | This doc merged | 1 week |
| M1 | Python motor + FOC sim | Float and fixed-point FOC both track an Iq step in sim | 2 to 3 weeks |
| M2 | HDL blocks in sim | Each block's testbench matches Python output | 3 to 4 weeks |
| M3 | FPGA hello world | Clean centre-aligned PWM with dead time seen on scope | 1 week |
| M4 | Spin on a cheap driver | FPGA spins the test motor open loop through a ready-made low-power driver board | 1 to 2 weeks |
| M5 | GaN board rev A design | Schematic + layout pass ERC/DRC, design reviewed, ordered | 3 to 5 weeks |
| M6 | Board bring-up | One phase switching into a resistor/inductor load at 12 V, then all 3 at 24 V | 2 weeks |
| M7 | **Closed-loop FOC on GaN board** | Motor holds commanded current and speed at 24 V | 2 to 3 weeks |
| M8 | Push it | Higher current, higher PWM frequency, efficiency and heat measured, write-up done | Ongoing |

**Why M4:** it proves the FPGA side works before your own board exists, so when M6 has problems you know they're on the board.

## 7. Budget (AUD)

| Item | Cost | Note |
|---|---|---|
| DE10-Lite | $0 | Already have |
| Test motor: DFRobot 4015, 24 V, with AS5600 encoder | $52 | Core Electronics, inc GST. 11 pole pairs, 7.2 Ω, gentle on mistakes |
| Bigger motor for M8 | $60 to $100 | **(guess)** |
| Cheap ready-made driver board for M4 | $20 to $30 | **(guess)** |
| AS5047P encoder board | $30 to $50 | **(guess)** |
| GaN parts, 2 boards: 6× LMG2100R044 or EPC23102 | $65 to $85 | Qty 10 price is lower |
| Current amps, 2 boards: 6× INA241 | $37 | |
| Other board parts (shunts, caps, regulators, connectors) ×2 | $80 to $120 | **(guess)** |
| PCB fab + assembly, 2 revisions | $150 to $250 | **(guess)**, depends on shipping and PCBA |
| Bench PSU, 30 V 5 A, current limit | $0 to $200 | **(guess)**, use a uni lab supply if you can |
| Safety + misc (fuses, XT60, e-stop, wire, clear shield) | $50 | **(guess)** |
| **Total** | **about $550 to $950** | Leave ~10% spare |

DigiKey AU ships free over $60, so batch your orders.

## 8. Safety

- **Start with a current-limited bench supply,** not a battery. LiPo packs can push hundreds of amps into a short and start fires.
- **Fuse the input** and add an **e-stop switch** you can hit without reaching over the board.
- **Braking pushes energy back into the supply.** Most bench PSUs can't absorb it, so the bus voltage jumps. Add enough bulk capacitance and a TVS diode, and don't stop the motor hard at first.
- **Clamp the motor down** and keep loose clothing and hair clear.
- **Wear safety glasses.** Failed power parts can burst.
- **Bring up slowly:** 5 V, then 12 V, then 24 V. Low current limit first. One phase before three.
- **Don't plug or unplug the motor while powered.**
- **Hot plate and hot air burn.** Use a stand and let parts cool down.
- 24 V counts as extra-low voltage under Australian wiring rules, so shock risk is low. Fire and burns are the real dangers.

## 9. Open questions

1. Do you have access to a bench PSU and a scope at uni? (Changes budget by up to $200.)
2. Do you want sensorless FOC as a stretch goal, or stick with an encoder?

## Sources

- [EPC23102 – DigiKey AU](https://www.digikey.com.au/en/products/detail/epc/EPC23102/21529594)
- [LMG2100R044 – DigiKey AU](https://www.digikey.com.au/en/products/detail/texas-instruments/LMG2100R044RARR/22531578)
- [EPC2218 – DigiKey AU](https://www.digikey.com.au/en/products/detail/epc/EPC2218/12821511)
- [LMG1210 – DigiKey AU](https://www.digikey.com.au/en/products/detail/texas-instruments/LMG1210RVRT/9953062)
- [INA241A1 – DigiKey AU](https://www.digikey.com.au/en/products/detail/texas-instruments/INA241A1IDGKR/21441982)
- [DFRobot 4015 motor – Core Electronics](https://core-electronics.com.au/dfrobot-4015-3-phase-bldc-motor-24v-1100rpm-3500gcm-as5600-encoder-foc-hollow-shaft-simplefoc.html)
- [MAX 10 ADC on DE10-Lite – tutorial](https://iot-kmutnb.github.io/blogs/teaching/fpga_tutorials/intro_adc_max10)
- [LMG2100R026 – DigiKey AU](https://www.digikey.com.au/en/products/detail/texas-instruments/LMG2100R026VBNR/25811484)
- [LMG3100R017 – DigiKey](https://www.digikey.ie/en/products/detail/texas-instruments/LMG3100R017VBER/26251106)
- [LMG3100R044 – DigiKey AU](https://www.digikey.com.au/en/products/detail/texas-instruments/LMG3100R044VBER/25796423)
- [BOOSTXL-LMG2100-MD user guide](https://www.ti.com/document-viewer/lit/html/SNOU216/GUID-8C3547F4-D4E0-4D66-B3CD-AF8B2D1863A6)
- [EPC9194 GaN motor inverter reference](https://epc-co.com/epc/products/demo-boards/epc9194) (useful layout reference; kit itself is far over budget)
