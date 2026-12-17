# Rev J prototype release review

**Quote and DFM only.** Both CAD versions passed ERC, DRC, connectivity and parity. No physical prototypes, Vivado implementation, oscilloscope captures, impedance coupons or thermal measurements are available. Use the R026 package for quotations. Keep both designs on hold for fabrication and power.

## FPGA and flash

![PWM comparison](renders/pwm.png)

Use exactly one PWM constraints file with [the ADC constraints](adc-interface.xdc). These are proposed HDL port names. The two versions require distinct bitstreams. Include variant and PCB revision in the firmware build identifier and verify the mapping before enabling any bridge.

| Variant | Output | U10 ball | Planar branches, mm | Vias |
|---|---|---|---|---|
| [R026](026/pwm.xdc) | V high | M4 → R12 | 37.80 → 25.38 | 5 → 4 |
| [R044](044/pwm.xdc) | V low | M3 → R11 | 35.12 → 30.34 | 3 → 3 |
| R044 | W low | M2 → R13 | 33.58 → 13.84 | 4 → 1 |

These bank 14 outputs share the 3.3 V bank with the ADC. The R044 V-low path remains a detour at 1.96 times the pad tree. Check simultaneous switching and relative gate delays. [The revision check](check_revision.py) permits only the listed U10 connectivity changes from Rev I and compares the six constraints to the three AND gates. Confirm pin legality, configuration states, pull resistors and timing in Vivado. Verify outputs remain inhibited through power sequencing, programming, brownout and loss of clock. Check commanded and observed dead time at every leg with the power stage inhibited first.

U45 now targets [W25Q16JVUXIQ](https://jlcpcb.com/partdetail/WinbondElec-W25Q16JVUXIQ/C2843335) in the existing USON footprint. Mode 001 and CCLK, chip select, DI and DO connections were checked against the netlist. The [AMD UG470 table 1-1](https://docs.amd.com/api/khub/documents/FOs3lXmlcWxBhTIFxVKyGA/content#page=10) 9,934,432-bit configuration fits in 16,777,216 bits. Reserve this part for one x1 master SPI image, with JTAG recovery. Two complete images will not fit. Before procurement check the EP, footprint, flash algorithm and actual image length. Validate repeated cold starts and interrupted programming on hardware.

## USB

[TI routing guidance](https://www.ti.com/lit/ug/sllu149e/sllu149e.pdf#page=19) gives a 90 Ω differential target. Both layouts now use 0.18 mm traces with approximately 0.21 mm edge gap on the coupled run. The short 0.15 mm escapes at the IC, ESD package and connector are discontinuities. Both signals stay on L1 above L2 copper with no vias. Summed lengths including branches differ by 2.23 mm, previously 3.32 mm. This excludes package paths and does not measure electrical skew.

[Cross-section results](USB-section.csv) from [the finite-volume model](usb_section.py) estimate 91.12 Ω straight and 91.06 Ω diagonal, against 98.85 Ω for the previous straight. A 5 µm to 2.5 µm grid change shifts the new straight result by 0.26 Ω. The calculation uses nominal 110 µm prepreg, Dk 4.5 and 35 µm rectangular copper. Varying prepreg alone from 95 to 125 µm moves the result from 84.91 to 96.37 Ω. Solder mask, roughness, etching, nearby copper, pad transitions and U47 capacitance are excluded. Obtain the actual [JLCPCB stack](https://jlcpcb.com/impedance), masked field solve and coupon result. Validate both plug orientations, eye quality and sustained transfers. Confirm ESD junction and return behaviour.

## Surge protection remains a release blocker

R026 uses the [100 V LM5017](Buck.md). The WE-MAPI selection and [5 V allocations](Rail-budget.csv) need confirmation on the first article. Use the [pilot limits](Pilot.md) for initial testing. For the legacy R044 converter only, [TI specifies 60 V operating and 65 V absolute maximum](https://www.ti.com/lit/ds/symlink/lmr16006.pdf#page=4). The [existing D1 clamp](Power.md) can exceed both. Retain a **54 V ceiling at U40 VIN relative to its local ground**, including ringing. A firmware stop cannot absorb stored mechanical energy. A higher-voltage buck alone would still leave the rest of the bus exposed.

For the instrumented prototype evaluate an external [ODrive Regen Clamp](https://docs.odriverobotics.com/v/latest/hardware/regen-clamp-datasheet.html) adjacent to the drive, downstream of a fused, precharged source. This is a bench candidate. It is physically larger than the controller. Verify battery isolation and BMS opening behaviour independently. Its maximum activation differential of 2.50 V gives 44.50 V with a stiff 42 V source. The existing 43.79–44.85 V trip range overlaps that point. Expect possible latched shutdown on braking. Keep the existing threshold and require deliberate re-arm. Thermal shutdown of the clamp removes the energy sink.

[Regen screening](Regen-screen.csv) models an abrupt 1 ms current injection, a reverse-blocked source, two capacitors, 20 mΩ cable resistance, lumped cable inductance and an ideal switched 1.8 Ω load. The remote 800 µF and 0.75 V release differential are typical values. The 2–100 µs delays are assumptions. At 42 V, 15 A injected, 40 µF effective on-board, 1 µH and 20 µs delay the board peaks at 45.63 V. At 20 µF, 15 µH and 100 µs it reaches **57.37 V**, failing the design ceiling. The maximum across tested 0.2 and 1 µH cases is 46.82 V. Use 1 µH as a provisional loop limit for evaluation. Neither that limit nor this model guarantees compliance.

At 44.5 V, 1.8 Ω would draw 24.7 A and dissipate about 1.10 kW while on. At 30 V it can absorb 16.7 A. This candidate requires pulse-energy and cooling review. Specify resistance including tolerance and hot drift, driver current, RTD and independent overtemperature response from actual inertia, load, speed, descent and duty. The 15 A battery draw target does not bound regenerated current. The model excludes source-driven surge, BMS disconnect, wiring distribution, parasitic ringing and load dump. Establish a separate source overvoltage limit and controlled connection. Have a power electronics lab prove the 54 V ceiling with differential measurements at U40 and J1 before use. If it cannot be guaranteed, change the auxiliary supply and requalify the voltage ratings before release.

## 15 A DC qualification remains open

At 42 V, 125 kHz, **15 A DC input and a separate simultaneous 15 A RMS per phase assumption**, [the heat budget](Thermal-budget.csv) gives the following screening limits.

| Variant | Drive and shunts | Input path including R1 | Subtotal | With 2 W additional heat | Maximum effective K/W for 30 K rise with allowance |
|---|---:|---:|---:|---:|---:|
| R026 | 5.19 W | 1.13 W | 6.33 W | 8.33 W | 3.60 |
| R044 | 7.56 W | 1.09 W | 8.65 W | 10.65 W | 2.82 |

The 2 W allowance is illustrative. Measure regulators, logic, MLCCs, wiring and contacts. The temperatures of the hottest junction and the motor-side boundary need separate treatment. The 30 K rise is a planning budget. Define component and interface limits from the actual ordered parts, maximum stator and ambient conditions, sensor uncertainty and design margin before testing. No phase current limit can be inferred from battery current alone.

1. After electrical release, use an instrumented dynamometer, independent current limiting and a guarded test fixture. Check protection first. Calibrate input current, phase currents, sensor polarity and temperature channels. Use the production enclosure, pads, connector, cable and clamping force.
2. Log input mean and RMS current, phase RMS and peaks, bus voltage, speed, torque, carrier, ambient, stator, lid, all bridge locations, shunts, U40, L40, capacitor bank and both XT30 contacts. Estimate junctions from validated thermal paths. Stop on rising contact resistance, abnormal behaviour, a protection event or a temperature limit.
3. At 36 and 42 V step to 5, 10, 12 then 15 A DC with a hot motor. Hold each point until the slowest channel changes less than 1 K over 10 minutes twice consecutively. Extend the soak if the motor is still heating. Include worst approved continuous speed and load. Evaluate low-speed and locked-rotor angle separately under phase limits. Never force a battery-current target at stall.
4. Repeat across builds and ambient corners. Record thermal equilibrium, uncertainty, maximum junction estimate, voltage margin and derating. The XT30 has no nominal continuous margin at 15 A. Require connector temperature and drop measurements. Publish the lowest verified current across required conditions.

Run `python3 qualification.py` after regenerating the DC and thermal CSVs. Run `python3 usb_section.py` separately with NumPy and SciPy.
