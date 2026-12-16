# Rev H electrical review

[Current design](Review.md) · [R026 sheets](026/Schematic.pdf) · [R044 sheets](044/Schematic.pdf) · [Netlist audit](check_revision.py)

## Hardware inhibit

U54 and U55 share V33 power. U55 is the DDC pinout of [TPS3700](https://www.ti.com/lit/ds/symlink/tps3700.pdf). The two open drains share R135 and drive U54 MR low when the gate supply falls or the bus rises beyond the window. The [TPS3808G33](https://www.ti.com/lit/ds/symlink/tps3808.pdf) supervises V33 and pulls OC_OK low. CT is deliberately open for a nominal 20 ms recovery delay after the rail conditions recover.

| Condition | Nominal behaviour | Component path |
|---|---|---|
| V33 below 3.07 V within supervisor operating limits | Clear latch | U54 SENSE |
| USB-only, GATE5 absent | Hold reset | U55 A → U54 MR |
| GATE5 rises past 4.60 V | Release gate undervoltage condition | R130/R131, 105 kΩ over 10 kΩ |
| BUS rises past 44.32 V | Clear latch | R132/R133/R134, two 549 kΩ over 10 kΩ |
| Signed input above +19.84 A or below −19.84 A | Clear latch | U4 or U56 |
| Phase estimate outside ±45 A instantaneous | Clear latch | U51, U52 or U53 |
| All faults gone | Q stays low until another rising ARM edge | U6 |
| RUN low | Inhibit gate commands independently of Q | U7 |

The two U55 limits use a rising 400 mV reference. Falling thresholds differ because of hysteresis. The 20 ms release delay applies to U54. Direct current trips bypass that delay. U6 has D and PRE_N tied high and active-low asynchronous clear. RUN low by itself leaves Q unchanged. Firmware must keep ARM and RUN low through startup, reject stale commands, validate supplies and measurements, then pulse ARM once on explicit authorisation. The red indicator also means disarmed.

**Where the protection stops.** The supervisors do not monitor CORE, AUX18 or FPGA DONE. A reconfiguration with good rails may retain Q. Gate undervoltage only detects bus loss once GATE5 falls. There is no dedicated lower BUS threshold, hardware dead-time generator, hardware command watchdog or guaranteed short-circuit interruption. Test simultaneous PWM commands, rail ramps below valid logic levels, reset recovery timing and gate bias independently. A motor can continue feeding the bus after PWM is inhibited. Provide a regenerative sink or suitable clamp sized for actual inertia and speed. No onboard dump load is fitted.

## Measurement and rails

Read the [10S input requirements](Power.md) before review. U40 is the 700 kHz X variant. AIN0 now uses a 25:1 divider. The 15 A continuous DC target needs active limiting in addition to the hardware trips.

U5 [INA241A3](https://www.ti.com/lit/ds/symlink/ina241a.pdf) drives TP10 and ADS1115 AIN1. Ideal output is V33/2 + 50 mV/A. At 3.3 V, U4 and U56 use complementary 2.49 kΩ and 10 kΩ dividers giving approximately 2.642 V and 0.658 V. Select the ADS1115 ±4.096 V range, stay within input pin limits and calibrate zero. The slow ADC cannot limit connector RMS current or catch all transients. The trip combines sources on a single line and does not encode the fault cause.

U103 and U203 measure U and W using 1 mΩ shunts and 20 mV/A around 1.5 V. Configure the [ADS7853](https://www.ti.com/lit/ds/symlink/ads7853.pdf) for external 3 V, 1× range. Ideal ±75 A span, 9.16 mA per count. Measure offset, polarity, gain and settling. Compute V = −U − W. U51/U52 use 0.60 and 2.40 V thresholds and U53 uses 1.05 and 1.95 V on the average. V shares the other two sensors. [TLV902x](https://www.ti.com/lit/ds/symlink/tlv9024.pdf) open drains can assert the common clear without FPGA execution.

[LMR16006](https://www.ti.com/product/LMR16006) feedback predicts 5.018 V. [TPS562242](https://www.ti.com/product/TPS562242) dividers predict 3.296 V and 0.999 V. Verify regulator variants, actual current at configuration and PWM load, AUX18 dropout, USB isolation and [Spartan-7 sequencing](https://docs.amd.com/r/en-US/ds189-spartan-7-data-sheet/Power-On/Off-Power-Supply-Sequencing). The nominal 600 mA gate supply also feeds downstream logic. No power budget is signed off.

## FPGA change

| ADC function | Rev F ball | Rev H ball | U20 |
|---|---|---|---|
| W sample B | D8 | R6 | 14 |
| U sample A | D7 | R7 | 13 |
| Clock | C6 | R8 | 12 |
| Chip select | D11 | R9 | 11 |
| Data to ADC | C7 | R10 | 10 |

These are bank 14 multiplexed configuration pins. The schematic straps 001 for Master SPI and supplies bank 14 at 3.3 V. Confirm user I/O availability after configuration, I/O standards, PUDC_B, startup drive states, clocking and timing against [AMD UG470](https://docs.amd.com/v/u/en-US/ug470_7Series_Config) and the selected Vivado part. [ADC constraints](adc-interface.xdc) are a port-name proposal. No RTL, implemented timing or physical FPGA verification is included. Keep R63 fitted so the ADC stays deselected while the FPGA pins float.
