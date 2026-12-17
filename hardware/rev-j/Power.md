# Rev J · 10S battery and drive envelope

**[Current PWM assignments, USB study, surge limits and thermal qualification](Qualification.md)**

**Design target** — 36 V nominal, 42 V fully charged, 15 A continuous battery input. Hold fabrication and energisation until protection, component ratings and cooling are qualified. The interface requires a protected pack, controlled connection and an external energy sink.

[Review](Review.md) · [Offline calculator](Study.html) · [PWM sweep](PWM-study.csv) · [DC path](DC-loss.csv) · [Thermal scenarios](Thermal.csv)

| Operating point | 36 V | 42 V |
|---|---:|---:|
| Input power at 15 A | 540 W | 630 W |
| Maximum ideal fundamental line-to-line RMS at linear SVPWM limit | 25.46 V | 29.70 V |
| ADS1115 AIN0 | 1.440 V | 1.680 V |
| Phase ripple at 25 µH and 125 kHz | 1.92 A p-p | 2.24 A p-p |

Confirm what the motor vendor means by 36 V. A winding requiring 36 V line-to-line RMS at the requested speed needs more bus voltage. Check back EMF, winding resistance, load, saturation and temperature. Battery input includes all drive losses.

## What changed electrically

- R026 uses the [100 V LM5017 study](Buck.md). L40 now uses a 22 µH WE-MAPI. Apply the tighter pilot limit in [Pilot.md](Pilot.md).
- R044 only. U40 uses [LMR16006X](https://www.ti.com/lit/ds/symlink/lmr16006.pdf), 700 kHz. At 42 V and 5.018 V out, ideal on-time rises from 57 ns on Y to 171 ns on X. The 2.1 MHz option lists 80 ns typical minimum. With 22 µH the ideal ripple is 0.29 A p-p at nominal frequency. Verify inductor saturation, current limit, loop response, start-up and total 600 mA load budget over temperature. D5 requires a 100 V 1 A Schottky with verified land pattern, leakage and dissipation. C40 is 2.2 µF 100 V, 0805. Screen GRM21BD72A225ME01L and confirm effective input capacitance and layout with the regulator supplier.
- D1 is [SMBJ43A](https://origin-savvis.littelfuse.com/~/media/electronics/datasheets/tvs_diodes/littelfuse_tvs_diode_smbj_datasheet.pdf.pdf#page=2). Its 43 V standoff accommodates the full pack. Its 69.4 V maximum clamp at 8.7 A exceeds the R044 regulator rating. R026 has more regulator headroom. Keep the provisional 54 V system ceiling and validate external surge and brake protection under BMS disconnect, hot plug and back-drive.
- R026 uses R132/R133 of 54.9 kΩ each over 1 kΩ R134. R044 retains 549 kΩ each over 10 kΩ. The R026 divider draws 0.379 mA at 42 V, about 7.9 mW per upper resistor. The lower impedance reduces sensitivity to input bias. Verify dynamic response on hardware. [TPS3700](https://www.ti.com/lit/ds/symlink/tps3700.pdf) nominal rising trip is 44.32 V. With 396–404 mV and ±0.1% resistors, the first-order range is 43.79–44.85 V before leakage, temperature drift and propagation delay. Cleanliness matters at about 40 µA. Inhibiting PWM cannot stop diode rectification. At 40 µF the bus only accepts 4.0 mJ between 42 and 44.32 V. Size the external sink from inertia, speed, repeat duty and pack acceptance. Default regenerative charging to disabled until the pack permits it. Provide independent pack undervoltage protection, fuse, polarity protection and precharge.
- R69/R70 = 240 kΩ / 10 kΩ. At ±4.096 V ADC range use 3.125 mV **bus** per signed count before calibration. Verify settling and loading against the [ADS1115](https://www.ti.com/lit/ds/symlink/ads1115.pdf), especially during power sequencing. R10 is 82 kΩ for the amber 36 V indicator, about 0.49 mA at 42 V. Require high-voltage 0402 resistors for R10 and R69 with ≥100 V working rating, adequate derated power and verified pulse curves. R10 dissipates up to 36 mW at 54 V ignoring LED drop. Resolve exact parts before ordering.

## DC input and connector

[AMASS XT30PW-M](https://xonstorage.blob.core.windows.net/pdf/3652800_XT30PWF_link.pdf#page=1) is rated 15 A. Keeping the flush connector leaves no continuous rating margin. At 15 A every additional milliohm in the contact pair or cable adds 225 mW. Measure four-wire drop and steady temperatures with production mating halves, cable, hot motor and closed housing. Derate or change the power entry if necessary. Any ripple on top of 15 A average pushes RMS above 15 A. Limit mean current to at most √(Iallowed² − Iripple,rms²), accounting for temperature, measurement uncertainty and pack limits.

| 15 A DC model, 100 °C copper | R026 | R044 |
|---|---:|---:|
| Positive feed before shunt | 1.040 mΩ | 1.040 mΩ |
| BUS to grouped bridge inputs | 2.293 mΩ | 2.221 mΩ |
| Grouped power grounds to J1 | 0.708 mΩ | 0.600 mΩ |
| R1 nominal | 1 mΩ | 1 mΩ |
| Total drop | 75.6 mV | 72.9 mV |
| Total dissipation | 1.134 W | 1.094 W |

[Export](export_dc.py) and [solver](dc_loss.py) use filled zones, tracks, lands, 35/17.5 µm outer/inner copper and 20 µm barrel plating. The 0.075 mm mesh ties like bridge contacts together ideally and assumes equipotential J1 pads. This optimistic spreading estimate omits mating contacts, solder, capacitor currents, unequal PWM loads and current crowding within lands. Repeat with actual stack and measure each branch. Specify R1 with margin above its 225 mW DC loss, Kelvin pickup, pulse rating and temperature coefficient.

At V33 = 3.3 V, U5 gives 1.65 V at zero. R026 now gives 1.95 V at +15 A and 1.35 V at −15 A with nominal hardware trips at ±19.83 A. R044 retains 2.40 V at +15 A and ±19.83 A trips. A slow telemetry loop cannot establish RMS limits. Use synchronous phase samples and PWM duties to estimate inverter input, reconcile with measured DC current and implement separate battery, phase, temperature and stall limits before commissioning. No control firmware is included.

## PWM and thermal trade-off

![Interactive calculator defaults](renders/study.png)

Start evaluation at 125 kHz because the [INA241](https://www.ti.com/lit/ds/symlink/ina241a.pdf) specifies PWM support through 125 kHz. Compare 100 kHz and verify current settling on the assembled board. Higher-frequency sweep rows are exploratory. At full linear modulation and unity power factor, 12 A RMS phase needs 14.70 A ideal DC. That leaves only 10.9 W for losses at 36 V. At 15 A RMS phase it needs 18.37 A before losses. Lower modulation can admit higher phase currents subject to separate thermal limits. Never infer a stall rating from battery current.

At 12 A RMS phase and 125 kHz the ideal sweep needs 33.94 µF effective for 1 V p-p and up to 7.80 A RMS capacitor current. Fit C3/C4 alongside the eight front capacitors. Screen [Murata GRM32EC72A106ME05L](https://www.digikey.sg/en/products/detail/murata-electronics/GRM32EC72A106ME05L/16033383) for all ten 10 µF 100 V positions. With 4 µF effective each, ripple falls from 1.06 to 0.85 V p-p. At 15 A RMS phase the requirement rises to 42.43 µF. Verify DC bias, ripple sharing, ESR, temperature, height, tolerance and aging. Each leg also has two 100 nF and one 220 nF 100 V bypass. Validate switching loops after reducing the 0603 value. No input inductor is assumed. Measure lead resonance and conducted emissions before adding any damped filter.

At 42 V, 12 A phase RMS and 125 kHz, typical hot bridge-only estimates are 2.59 W R026 and 3.54 W R044. The [sweep](sweep.py) uses 25 V/ns, 15 ns reverse intervals at 2 V and constant equivalent capacitance scaled from 24 V energy estimates. Replace this approximation with measured switching energy. The [hot sensitivity model](thermal.py) uses maximum room-temperature resistance with typical hot multipliers, two phase shunts and modelled phase copper. Neither includes control power, gate-driver overhead, capacitor heating, contact loss or motor heat. See [R026](https://www.ti.com/lit/ds/symlink/lmg2100r026.pdf) and [R044](https://www.ti.com/lit/ds/symlink/lmg2100r044.pdf).
