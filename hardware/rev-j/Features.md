# Rev J electrical review

[Current design](Review.md) · [R026 sheets](026/Schematic.pdf) · [R044 sheets](044/Schematic.pdf) · [Netlist audit](check_revision.py)

## Hardware inhibit

### Simplification decision

| Function | Rev H | Rev J |
|---|---|---|
| Eight current trip channels | U4, U51, U52, U53, U56 | U51 and U53, both TLV9024RTER |
| DC references | Two dividers, four resistors | R64, R65, R137 shared ladder |
| Gate and bus faults | U55 through U54 | U55 wired directly to OC_OK |
| 3.3 V reset and nominal 20 ms delay | U54, C130 and R135 | Removed |
| Independent trip memory and RUN inhibit | U6 and U7 | Retained |
| Fitted placements / assembly groups | 217 / 75 | 214 / 76 (R026), 207 / 74 (R044) |

Removed U4, U52, U54, U56, C78, C96, C130, C132, R135 and R136. The loss of one 3.3 V monitor is the only intentional reduction in monitored conditions. Each quad now shares a supply, die and bypass across four channels. Check common faults and loading on OC_OK. There is no measured assembly saving yet. Confirm JLCPCB stock, stencil, inspection and pricing for the [TLV9024 RTE](https://www.ti.com/lit/ds/symlink/tlv9021.pdf#page=5). The local footprint uses the RTE0016C example 0.24 × 0.60 mm outer pads at 0.5 mm pitch, 2.8 mm opposing centre distance and 1.68 mm exposed ground pad. The paste aperture and approximate 3D body need assembly review.

**Why retain U55 and U6?** Both [R026](https://www.ti.com/lit/ds/symlink/lmg2100r026.pdf#page=12) and [R044](https://www.ti.com/lit/ds/symlink/lmg2100r044.pdf#page=12) have local VCC and bootstrap lockouts. These do not remember a fault. USB can keep logic running when GATE5 disappears. With V33 valid, U55 clears U6 on loss of gate supply, so a stale RUN cannot restart PWM just because power comes back. U55 already monitors overvoltage on its other channel. Dropping the gate check would save only R130 and R131 while keeping that IC. Removing the latch would also let short overcurrent pulses disappear before firmware responds.

The two open drains on [TPS3700](https://www.ti.com/lit/ds/symlink/tps3700.pdf) share R127 with eight current comparator outputs. Verify low-level voltage, total leakage, capacitance, rise time, minimum clear pulse and recovery at U6 with the actual FPGA input attached.

| Condition | Nominal behaviour | Component path |
|---|---|---|
| V33 brownout or ramp | Latch state and logic outputs unqualified | No dedicated supervisor |
| USB-only, GATE5 absent | Hold reset | U55 A → OC_OK |
| GATE5 rises past 4.60 V | Release gate undervoltage condition | R130/R131, 105 kΩ over 10 kΩ |
| BUS rises past 44.32 V | Clear latch | R132/R133/R134, R026 two 54.9 kΩ over 1 kΩ, R044 two 549 kΩ over 10 kΩ |
| Signed input outside ±19.83 A | Clear latch | U53 channels 3 and 4 |
| Phase estimate outside ±45 A instantaneous | Clear latch | U51 for U and W, U53 channels 1 and 2 for V |
| All faults gone | Q stays low until another rising ARM edge | U6 |
| RUN low | Inhibit gate commands independently of Q | U7 |

The two U55 limits use a rising 400 mV reference. Falling thresholds differ because of hysteresis. Release is asynchronous with no intentional delay. U6 has D and PRE_N tied high and active-low asynchronous clear. RUN low by itself leaves Q unchanged. Firmware must keep ARM and RUN low through startup, reject stale commands, validate supplies and measurements, then pulse ARM once on explicit authorisation. The red indicator also means disarmed.

**Where the protection stops.** V33, CORE, AUX18 and FPGA DONE have no independent reset supervision here. A reconfiguration with good rails may retain Q. Gate undervoltage only detects bus loss once GATE5 falls. There is no dedicated lower BUS threshold, hardware dead-time generator, hardware command watchdog or guaranteed short-circuit interruption. Test simultaneous PWM commands, rail ramps below valid logic levels, reset recovery timing and gate bias independently. A motor can continue feeding the bus after PWM is inhibited. Provide a regenerative sink or suitable clamp sized for actual inertia and speed. No onboard dump load is fitted.

### Brownout release gate

U6 is not guaranteed to start cleared if V33 rises after GATE5 is valid. ARM and RUN pull-downs cannot establish Q. Do not trust the red LED or TRIPPED until logic is valid. Firmware must check for stale armed state before issuing RUN. Block startup on any ambiguous state. No firmware implementation or measured restart guarantee is included.

With power-stage operation physically inhibited, monitor V33, GATE5, OC_OK, ARM, RUN, TRIPPED and ENABLE during cold ramps in both orders, USB-only transitions, USB backfeed, repeated dips across configuration thresholds and FPGA reload. Repeat while armed, RUN held high and faults applied. Confirm no unintended ENABLE pulse or automatic restart and a fresh deliberate arm sequence after a fault. Test the two DC thresholds, U, W and reconstructed V independently. Restore supervised reset before release if safe startup and recovery cannot be demonstrated across corners.

## Measurement and rails

Read the [10S input requirements](Power.md) before review. R026 uses the [LM5017](Buck.md). R044 retains the 700 kHz X variant. AIN0 now uses a 25:1 divider. The 15 A continuous DC target needs active limiting in addition to the hardware trips.

U5 [INA241 family](https://www.ti.com/lit/ds/symlink/ina241a.pdf) drives TP10 and ADS1115 AIN1. R026 uses INA241A2 at 20 mV/A around V33/2. At 3.3 V the 2.37 kΩ / 1.50 kΩ / 2.37 kΩ ladder gives 2.0466 V and 1.2534 V. The ±4.096 V ADC range gives 6.25 mA per count. A 1 mV comparator error represents 50 mA. R044 retains INA241A3 at 50 mV/A with 2.49 kΩ / 7.50 kΩ / 2.49 kΩ. Never mix the amplifier and resistor variants. Both thresholds move with V33. Select the ADS1115 ±4.096 V range, stay within input pin limits and calibrate zero. The slow ADC cannot limit connector RMS current or catch all transients. The trip combines sources on a single line and does not encode the fault cause.

U103 and U203 measure U and W using 1 mΩ shunts and 20 mV/A around 1.5 V. Configure the [ADS7853](https://www.ti.com/lit/ds/symlink/ads7853.pdf) for external 3 V, 1× range. Ideal ±75 A span, 9.16 mA per count. Measure offset, polarity, gain and settling. Compute V = −U − W. U51 uses 0.60 and 2.40 V thresholds and U53 uses 1.05 and 1.95 V on the average. V shares the other two sensors. [TLV902x](https://www.ti.com/lit/ds/symlink/tlv9024.pdf) open drains can assert the common clear without FPGA execution.

R026 targets about 5 V after ripple injection. R044 [LMR16006](https://www.ti.com/product/LMR16006) feedback predicts 5.018 V. [TPS562242](https://www.ti.com/product/TPS562242) dividers predict 3.296 V and 0.999 V. Verify regulator variants, actual current at configuration and PWM load, AUX18 dropout, USB isolation and [Spartan-7 sequencing](https://docs.amd.com/r/en-US/ds189-spartan-7-data-sheet/Power-On/Off-Power-Supply-Sequencing). The nominal 600 mA gate supply also feeds downstream logic. No power budget is signed off.

## FPGA change

| ADC function | Rev F ball | Rev J ball | U20 |
|---|---|---|---|
| W sample B | D8 | R6 | 14 |
| U sample A | D7 | R7 | 13 |
| Clock | C6 | R8 | 12 |
| Chip select | D11 | R9 | 11 |
| Data to ADC | C7 | R10 | 10 |

These are bank 14 multiplexed configuration pins. The schematic straps 001 for Master SPI and supplies bank 14 at 3.3 V. Confirm user I/O availability after configuration, I/O standards, PUDC_B, startup drive states, clocking and timing against [AMD UG470](https://docs.amd.com/v/u/en-US/ug470_7Series_Config) and the selected Vivado part. [ADC constraints](adc-interface.xdc) are a port-name proposal. No RTL, implemented timing or physical FPGA verification is included. Keep R63 fitted so the ADC stays deselected while the FPGA pins float.
