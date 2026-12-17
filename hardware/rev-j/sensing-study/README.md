# R044 current sensing experiment

**Feasibility only. Keep the released quote files separate.** Run `python3 screen.py` with Shapely and KiCad 10 footprints. Placement-study.csv uses project-relative coordinates and the current 044/courtyards.json. The screen checks nominal same-side courtyards only. It excludes copper routing, opposite-side through holes, shaft field interactions, bypass loop quality and actual production tolerances. These are proposed placements, not a CPL.

## Parts and cost

At two boards using the 17 December 2026 JLC listing tiers, three [INA240A1PWR](https://jlcpcb.com/partdetail/C93965) at $3.1306 plus two [ADCS7476AIMFX/NOPB](https://jlcpcb.com/partdetail/C91530) at $2.1614 total $13.7146 per controller. The current three amplifiers plus U20 cost $27.4598. For ten controllers the candidate costs $10.9255 per controller and the current set costs $22.9487. These comparisons exclude bypass changes, minimum buys, setup and validation. Keep all shunts, the 3 V reference and hardware comparators.

## Candidate connections

Use the PW table in the [INA240 datasheet](https://www.ti.com/lit/ds/symlink/ina240.pdf). For U5, U103 and U203 map new pins 1–8 to old pins 4, 8, 1, 2, 6, 3, 7, 5 respectively. Pin 1 reserved to ground. Reroute both Kelvin leads together. Keep 20 V/V and 1 mΩ, so 20 mV/A. REF1 remains V33 on U5 and REF3 on the two phase channels. REF2 remains ground. Keep comparator inputs upstream of ADC filters. Check new supply bypass locations and output drive with the existing 22 Ω and 1 nF filters.

For each [ADCS7476](https://www.ti.com/lit/ds/symlink/adcs7476.pdf), pins 1–6 are quiet 3.3 V, GND, filtered phase input, R8 SCLK, independent SDATA to FPGA R7 (U) or R6 (W), and R9 shared active-low CS. Keep R63 and release FPGA R10 from ADC service. Disconnect old SYS5 and REF_A/B paths at the ADC. Keep U21 for phase bias and trip thresholds. Repurpose C74/C75 as local 100 nF and C76 plus one new 1 µF for local 3.3 V bypass. Re-evaluate the two 10 µF reservoirs and zero-ohm links. Keep sensor wiring clear of the magnetic encoder opposite the ADC area.

CS falling samples both channels. Capture four leading zeros and 12 MSB-first data bits over 16 clocks. At 12.5 MHz this takes 1.28 µs plus setup, hold and quiet time. Check FPGA timing, CS skew, aperture mismatch and return to acquisition. Reconstruct V only after offset and gain calibration. Ideal conversion is (code × measured VDD / 4096 − measured zero) / 0.020. Nominal zero is 1862 counts at 3.3 V. At zero current 1% uncorrected supply error can mimic about 0.75 A. Test with the real rail noise and switching transients. An independent supply reference error is shared across both samples and adds in the reconstructed phase.

## Before adopting

1. Prefer testing the two ADCs first with existing INA241s. Compare with the present ADC at zero, low torque and both current polarities. A 40.28 mA ideal LSB replaces 9.16 mA. Verify input settling, noise and reference coupling while clocking both devices.
2. Test the INA240 separately with representative switching edges. Its typical 9.6 µs output settling time to 0.5% is a step-response figure. It does not determine PWM recovery, propagation delay or a safe PWM limit. Timing.csv compares time scales only. Measure actual valid windows versus duty and modulation, especially at 80–125 kHz. Capture common-mode peaks at the pins against the −4 to 80 V operating range.
3. Verify the complete analog fault path with current-limited injection and disabled power stages before loaded tests. Measure trip latency, overshoot, false trips, latch and shutdown at both polarities. Bound extra current using measured current slope times worst-case trip latency. Retain the current design if margins cannot be demonstrated. Recheck the 60 V regulator protection separately.
