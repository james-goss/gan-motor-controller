> **Earlier routing study at e3a2345.** See the [current review](Review.md) for updated placement, sensing, protection, ground layers, copper, thermal assumptions and open issues. Linked plots and data files now show the new routing.

# PWM frequency, losses and DC link

Use **150 kHz as the first comparison point** with an R026, 24 V and a 25 µH phase. Keep 125 and 200 kHz in the test plan. This is a conditional choice. A measurement of incremental phase inductance at operating current, capacitor bias curves or a different ripple target can change it.

[Download the interactive calculator](Study.html) and open locally. [CSV sweep](PWM-study.csv) · [Reproducible simulation](sweep.py)

![Interactive study at its initial settings](renders/study.png)

## Current and heat budget

TI's product names round the on-resistance. The [R044 data sheet](https://www.ti.com/lit/ds/symlink/lmg2100r044.pdf) and [R026 data sheet](https://www.ti.com/lit/ds/symlink/lmg2100r026.pdf) give these values in §5.5 at 25 °C, 16 A, 5 V bias. Figures 5-4 and 5-6 supply the approximate energy and hot resistance factors. The graphs use different currents and are typical, so the hot comparison is a sensitivity estimate.

| Parameter | LMG2100R044 | LMG2100R026 |
|---|---:|---:|
| Typical HS / LS, mΩ | 4.4 / 4.3 | 2.7 / 2.6 |
| Maximum HS / LS at test point, mΩ | 6.0 / 5.7 | 3.5 / 3.5 |
| Typical average at 25 °C, mΩ | 4.35 | 2.65 |
| Approx. multiplier at 100 °C | 1.39 | 1.22 |
| Gate charge per FET at 50 V | 7.3 nC | 12 nC |
| Approx. Eoss per device at 24 V / 28 V | 0.16 / 0.21 µJ | 0.27 / 0.35 µJ |

With balanced sine phases, the high and low switches each handle about half the mean square current. Counting six times the phase RMS squared would double the answer. Across three legs, conduction is 3 × I² × mean R. At 10 A RMS and 25 °C that is 1.305 W versus 0.795 W. The 39% reduction implies 28% more RMS current for equal **conduction alone** at 25 °C.

### Three bridges combined at 10 A RMS, 24 V, 150 kHz, assumed 100 °C junction

| Loss term | R044 W | R026 W |
|---|---:|---:|
| Channel conduction | 1.814 | 0.970 |
| Voltage / current overlap | 0.093 | 0.093 |
| Output capacitance | 0.144 | 0.243 |
| Gate charging | 0.033 | 0.054 |
| Reverse conduction | 0.243 | 0.243 |
| **Modelled total** | **2.327** | **1.603** |
| Plus two phase shunts | 2.527 | 1.803 |

I adapted TI equations 3–5 on page 17 to a rotating sinusoidal load. Mean absolute current is 2√2 I/π. Per leg, overlap uses V × mean absolute I × (V / 25 V/ns) × f. Stored energy uses 2 Eoss × f per leg, replacing the fixed 50 V capacitance approximation. Gate drive is 2 Qg × 5 V × f. Reverse loss assumes two effective 15 ns intervals per period at 2 V. This is a sensitivity input, not a timing recommendation. Actual reverse conduction depends on current direction, commutation and propagation skew. Sweep 0–40 ns in the calculator. A 10 ns change shifts the 10 A, 150 kHz estimate by 0.162 W.

At equal 100 °C bridge watts, 10 A on R044 maps to **12.84 A on R026**, or **12.44 A** when both designs also pay for two 1 mΩ phase shunts. At 25 °C the corresponding estimates are 11.88 and 11.57 A. At 12 A and 100 °C, R026 plus the two shunts dissipate about 2.39 W. A 20 A sinusoidal peak corresponds to 14.14 A RMS before ripple. It is a separate burst target. A stalled rotor can concentrate loss in one leg. Validate that condition separately.

See the [phase copper calculations](Phase-loss.md) for the 55 mm board. Add the copper loss separately when using the totals above.

These figures exclude dynamic on-resistance, driver overhead, bootstrap recovery, PWM harmonic current, DC shunt and connector losses, PCB losses, motor losses, regulators and FPGA. Total board heat will be higher. Do not turn TI's package current numbers or the equal-loss calculation into a board rating.

## How frequency buys space

The sweep integrates each of the seven intervals of ideal symmetric SVPWM. It scans 101 modulation levels, 121 electrical angles in one sextant and 91 current offsets from −90° to +90°. The source supplies period-average DC current. Subtract the floating neutral potential for motor ripple and integrate capacitor current for bus ripple. Independent maxima give approximately Vbus/(6 Lphase f) and √2 Iphase,rms/(4 Ceff f). The maxima can occur at different operating points. The simulated bank current reaches about 6.50 A RMS at 10 A phase RMS. Sharing between distant capacitors will be uneven.

| kHz | R044 / R026 W at 100 °C | Phase A p-p at 25 µH | Bus V p-p at 32 µF | Effective µF for 1 V p-p | 1210 count at 4 µF each¹ |
|---:|---:|---:|---:|---:|---:|
| 50 | 1.99 / 1.18 | 3.20 | 2.21 | 70.7 | 18 |
| 100 | 2.16 / 1.39 | 1.60 | 1.10 | 35.4 | 9 |
| 125 | 2.24 / 1.50 | 1.28 | 0.88 | 28.3 | 8 |
| **150** | **2.33 / 1.60** | **1.07** | **0.74** | **23.6** | **6** |
| 200 | 2.50 / 1.81 | 0.80 | 0.55 | 17.7 | 5 |
| 250 | 2.67 / 2.03 | 0.64 | 0.44 | 14.1 | 4 |

¹ Charge criterion only. The eight fitted positions occupy about 117 mm² of courtyard, with two more taking about 29 mm² on the reverse. Retain the six bridge ceramics and two inlet parts for spreading and local loops even if a calculation suggests fewer. The 50 mm core is also set by the FPGA, encoder, holes, connectors and routing. Raising PWM does not shrink the independent buck inductors. At 200 MHz a centre-aligned counter has roughly 667 up-counts at 150 kHz and 500 at 200 kHz. Choose an integer divider and validate actual sampling windows.

Using provisional 1 V bus and 1.5 A motor peak-to-peak goals, 28 V and 25 µH require at least 124.4 kHz on motor ripple alone. 125 kHz has almost no margin. 150 kHz gives 1.24 A at 28 V. A 10 µH motor needs about 311 kHz for the same goal at 28 V. Revisit the motor or ripple target in that case. With 50 µH and 40 µF effective, 100 kHz becomes plausible. Increasing 150 to 200 kHz costs about 0.21 W on R026 with fixed current, for 25% less ripple. At 24 V, very light loads below roughly 3.8 A RMS in the hot scenario may favour R044 because of its lower capacitive losses.

## Is the DC link adequate?

C1/C2 and C109/110, C209/210, C309/310 give 80 µF nominal. C3/C4 add an optional 20 µF, shown populated for fit. Local Cx04/05/06 add 3.6 µF nominal across three legs, intentionally excluded from the bulk calculation. The regulator input, bootstrap and logic capacitors are excluded too. The earlier 100 µF electrolytic is absent. Roles are proposed because the study has no nets.

At 150 kHz and 10 A RMS, a 1 V target requires **23.6 µF effective**. At 12 A it requires 28.3 µF. A tighter 0.5 V target at 10 A needs 47.1 µF. Eight parts retaining 4 µF each meet the first two ideal tests. Even ten such parts miss the tighter one. At an instantaneous 20 A phase amplitude, allow 33.3 µF for 1 V. Validate the actual 50 V X7R part at 24–28 V using its [bias and temperature data](https://www.murata.com/-/media/webrenewal/tool/library/common-pdf/note/note_dynamic-model_mi101e.ashx?cvid=20250523010520000000&la=en-us), tolerance, aging and measured ripple temperature. The 4 µF figure is illustrative. A local load step, cable resonance or regenerative stop can dominate this calculation.

**Leave a main series inductor out of the baseline.** Keep paired DC conductors short and connect local VIN–PGND ceramics with small opposing loops. Measure differential bus ripple at J1 and each leg, input current, switch-node overshoot and conducted emissions at representative cable lengths. A 1 µH lead with 32 µF resonates near 28 kHz before damping. Adding an inductor can move this resonance into the control band and add saturation, drop and heat. If needed, try controlled-ESR bulk or a series RC damping branch across the input near the drive, then a damped differential filter after checking source/load impedance. A common-mode choke addresses measured common-mode cable noise. Tune optional switch-node RC snubbers separately from ring measurements. No such filters or snubber footprints are populated here. See [TI bulk sizing](https://www.ti.com/lit/an/slvaft0/slvaft0.pdf) and [input filter damping](https://www.ti.com/lit/an/snva538/snva538.pdf).

A 32 µF bank absorbs just 3.33 mJ from 24 to 28 V. At 28 V the specified bus has no remaining headroom. Define permissible regenerative energy, battery/BMS charge acceptance, supply sink capability and a fast overvoltage response. Provide an external energy sink or brake path when the source cannot absorb the energy. Size the TVS from actual pulse current and wiring overshoot, and verify worst-case clamp against every downstream limit including the 50 V ceramics. A TVS is for transients. It cannot absorb sustained braking.

## Input-current limit

With linear SVPWM, unity power factor and maximum modulation, the ideal average DC input can reach √(3/2) times phase RMS. At 10 A this is 12.25 A, at 12 A it is 14.70 A and at 12.44 A it is 15.24 A, before additional losses or ripple. At low speed it can be much lower. The proposed 15 A XT30 therefore needs an independent DC current and temperature limit, especially if the phase rating increases. Measure actual connector RMS current and contact rise at hot ambient with the real mate and harness.
