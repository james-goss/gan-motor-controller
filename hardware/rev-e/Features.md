# Feature review and decisions

Compared against the actual [main power schematic at bf1c396](https://github.com/james-goss/gan-motor-controller/tree/bf1c396/hardware/power-board), [round Rev C at 4f0868a](https://github.com/james-goss/gan-motor-controller/tree/4f0868a/hardware/fit-study), and [updated 50 mm plan at e674d06](https://github.com/james-goss/gan-motor-controller/blob/e674d06/docs/project-plan.md). The main branch documents a different, superseded split architecture. Rev E is a placement proposal. A fitted package below means space has been reserved. All nets, routing, component qualification and functional tests remain open.

## What is present and what is missing

| Function | Repository intent | Rev E and remaining work |
|---|---|---|
| Mechanics | 50 mm round, 6 layers, encoder on axis | 50 mm envelope with a short flat, provisional 1.6 mm stack, three M2 holes on Ø44.3. Rear housing is a reference design. The 5 mm XT30 exceeds the original height goal. The circular alternative meets the lower DC height goal. |
| Power train | Three LMG2100R044 bridges, earlier separated outputs | Two distinct board files. R044 uses RAR17, R026 uses VBN18. All three exits at 30° pitch, stages at 48°. Local bootstrap, VCC and bus ceramics, logic AND gates and input pulldowns included. Review driver bypass, return paths, phase copper, Kelvin connections and thermal pads. |
| DC input | Older XT60, 100 µF electrolytic, SMCJ48A. Rev C used solder pads | Recessed XT30PW-M, SMBJ30A placeholder, DC shunt and 8 + 2 large ceramic positions. No onboard fuse, reverse-polarity device, precharge, brake resistor or fast bus voltage trip. Select protection for the new voltage and source. |
| Phase current | Main had two isolated AMC3306 channels and 2 mΩ shunts. Round plan chose U/V, Rev C left optional W | Two 1 mΩ phase shunts R110/R210, INA241A3 devices U103/U203, RC pairs, [dual 14-bit simultaneous ADS7853](https://www.ti.com/product/ADS7853) and REF3030. Reconstruct W as −(U+V) for a three-wire motor. W needs uninterrupted phase copper. Simultaneous sampling, offsets and gain calibration still required. There is no independent W measurement or residual-current check. |
| Current signal chain | Bidirectional and PWM-synchronised | At 50 V/V and 1 mΩ, ±20 A is ±1 V around a proposed 1.5 V midpoint. Implement the actual reference, ADC range, bias drive, supply bypass and acquisition settling. The nominal 22 Ω / 1 nF pole is 7.23 MHz. Check switching recovery with the [INA241 data](https://www.ti.com/product/INA241A), ADC input kickback and the real sample window. |
| Fault shutdown | Fast bus comparator, all PWM disabled, latched by FPGA | R1 is a **separate 1 mΩ DC-link shunt**. U4 comparator and three dual ANDs are present. A 20 A bus pulse gives just 20 mV. Missing bus amplifier, threshold/reference network, hysteresis, fault latch, reset and verified gate-off path. DC current can miss circulating phase current. A single comparator cannot cover every fault. |
| Monitoring | Main had LM75, DC current amp and ADS1115 | ADS1115 and RT1 by V are placed. Add NTC bias, VBUS divider, bus-current conditioner, input protection and filters. The slow ADC cannot be the only rapid trip. No calibrated junction sensing. |
| Encoder | AS5047P, shaft-end magnet | Centred on the motor face with two caps and 4.8 mm radial component reserve. Need SPI and timeout handling, a real magnet stack and angle error tests with phase current flowing. |
| FPGA and memory | Spartan-7 XC7S25, oscillator, boot flash | U10, Y1, U45, 22 FPGA supply capacitor positions. Pin assignment, boot straps, rail sequencing, flash ownership, escape routing and timing still open. |
| Supply tree | Bus-only 5 V gate power, USB or bus logic, 3.3/1.8/1.0 V | U40–U44 and three inductors are placeholders. Define converters, passives, enable logic and USB backfeed control. Gate drive must remain disabled on USB alone. Confirm 5 V bias headroom for both bridges. |
| USB and JTAG | CH347F programming/UART and JTAG pogo | J3, U46, Y2, U47 and J7 placed. No isolation, USB-C CC resistors, detailed straps or arbitration between JTAG masters. Confirm reference clock and pogo access before assembly. |
| CAN | Non-isolated CAN with selectable 120 Ω termination | 1.4 mm [JST ACH](https://www.jst-mfg.com/product/index.php?lang=2&series=9), TCAN1044-class package and JP1 footprint. Proposed contacts 1 H, 2 L, 3 GND. Add line protection, explicit termination switching and bypass parts. Check [TCAN1044V](https://www.ti.com/product/TCAN1044V) suffix, 5 V VCC and FPGA-compatible VIO. CAN FD controller and protocol remain HDL work. |
| Instrumentation | Main has probe points and optional per-leg RC snubbers. Round plan calls for PWM, rail, ADC, phase and ground access | Dedicated signal/return probe pairs, snubber tuning pads, gate supply damping options and explicit AGND return implementation are missing. Do not copy an old AGND net tie without checking TI §8.4. |
| Firmware | Centre-aligned PWM, FOC, rotor position, current control, HIL axes, protection, regen limiting, host telemetry and recovery images | Hardware intent only. No new HDL or firmware. The study does not implement CTU CAN FD, CANopen, MultiBoot, GUI, firmware update, motor model, fault handling or closed-loop control. |

## Five status lights

Each LED has a dedicated resistor position. These 0402 values are starting points for efficient low-current LEDs. Choose parts by actual forward voltage and brightness. Check working voltage, pulse rating, hot derating and GPIO current.

| Silk | Parts | Colour and proposed behaviour |
|---|---|---|
| 24V | D10 / R10 47 kΩ | Amber when the DC bus is present, even with gates disabled. Roughly 14 mW in the resistor at 28 V for a 2 V LED. |
| 5V | D11 / R11 5.6 kΩ | Green on the bus-derived 5 V driver supply before the logic OR. Deliberately dark on USB alone. |
| 3V3 | D12 / R12 2.2 kΩ | Green on regulated logic, including USB-only debug. Select a low-Vf green part. |
| HB | D13 / R13 1 kΩ | Blue, 1 Hz while completed control frames arrive. Stop or flag watchdog expiry when progress stops. |
| FLT | D14 / R14 2.2 kΩ | Red steady while the hardware fault is latched. Buffer so the indicator cannot load the trip signal. |

The viewer demonstrates run, fault and off. It does not simulate electrical behaviour. Rail lamps indicate presence only. The old separate configuration DONE indicator was traded for heartbeat. Provide a DONE test point or a startup code if boot diagnosis matters.

## Decisions to prioritise

1. **Before layout** finish the hardware trip and bus analogue chain, including a fail-safe gate inhibit independent of configured logic. Define reset behaviour, bus voltage limits and what absorbs braking energy on both a pack and a non-sinking bench supply. Add basic USB and CAN support networks and a fused source plan.
2. **For the first build** add a compact ground-referenced probe strip, optional per-phase RC snubber lands close to the switching devices, and a second temperature channel on the carrier or stator. Keep the strain relief and check magnetic error before freezing the DC shunt.
3. **Useful extras for an actuator** include a hardware watchdog, fault snapshot with peak bus voltage and current, a CAN service bootloader with a known-good image and calibration stored per motor. A third measured current channel only earns its area if independent diagnostics are a requirement. It also needs an additional ADC channel.
4. **Defer unless explicitly needed** galvanic isolation, redundant encoder input, a local brake chopper and an auxiliary fan connector. Each changes space, cooling, protection or grounding. Revisit the brake path immediately if the actual application needs sustained energy dissipation.
