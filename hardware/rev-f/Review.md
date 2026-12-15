# Rev F · dedicated grounds and 15 A phase design

[3D viewer](Viewer.html) · [Six-layer plots](Routing.pdf) · [Probe maps](Test-points.pdf) · [R026 schematic](026/Schematic.pdf) · [R044 schematic](044/Schematic.pdf) · [Prior review](Review-baseline.md)

**Engineering review only. Hold fabrication and powered testing.** Prefer R026 for thermal margin. The target is 15 A RMS per phase in balanced operation, 21.2 A peak before ripple. There is no validated continuous or burst rating. The existing connector limits speed and torque combinations.

![Updated R026](renders/Rev-F-026-top.png)

## Placement and return paths

- Kept the 55 mm outline, port cluster, shaft datum, 60 mm enclosure and mirrored U/W sensing. Translated the three bridges, bypass groups and local gate circuits 1.30 mm radially outward. Adjacent bridge spacing increased from 10.58 to 11.63 mm on R026 and 10.74 to 11.80 mm on R044. Motor lands sit at radius 23.65 mm and 30° pitch. Shunts stay at 22.85 mm because their outer corners already approach the rim.
- Moved the thermal interfaces and lead passages with the stages. The outer rear pads shrink from 4.8 × 5.6 to 4.8 × 4.3 mm to avoid the shunts. The smaller contact area may offset part of the spacing benefit. Validate compression, insulation, exposed metal and contact area. [Geometry checks](geometry.txt) cover nominal placement and selected mesh vertices only.
- Each L2 and L5 ground fill is one connected region with zero routed tracks. Filled areas are 1,741 mm² per plane on R026 and 1,759 mm² on R044. The switching windows and via antipads still interrupt local return paths. Removed a redundant cutout under the bus sensor. The outer encoder clock no longer crosses a switching window.
- L1, L3, L4 and L6 now share phase current within the motor sector. Local cutouts in the DC trunk keep unrelated copper out. The U/W output banks have eight mirrored 0.30 mm drilled vias per shunt, up from five. R026 upstream U/V/W counts are 11/10/11 and R044 counts are 10/8/11. [Via positions](Via-options.csv) flag two and three lands respectively touching thermal reserves. Review tenting, planarity and dielectric isolation with the fabricator. [Path estimates](Phase-options.csv) use a 0.05 mm grid. Use [fine mesh results](Phase-loss.md) for loss budgeting.

![L5 ground and switching windows](renders/returns.png)

## Sensing and shutdown

- U103/U203 use the [INA241A2](https://www.ti.com/lit/ds/symlink/ina241a.pdf) with 1 mΩ shunts and 20 mV/A about 1.5 V. With a 3 V external reference in the [ADS7853](https://www.ti.com/lit/ds/symlink/ads7853.pdf) 1× range the ideal span is ±75 A at 9.16 mA/count. Actual amplifier swing, settling and error narrow that span. Calibrate zero, gain and polarity. Sample U and W simultaneously and compute V = −U − W. Use the KiCad net column in Pins.csv for firmware mapping.
- U51/U52 [TLV9022](https://www.ti.com/lit/ds/symlink/tlv9024.pdf) windows monitor IU and IW ahead of the ADC filters at 0.60 and 2.40 V. U53 monitors their average at 1.05 and 1.95 V. All nominally correspond to ±45 A instantaneous. R120–124 divide REF3. Specify matched precision resistors and budget offset, reference error, propagation delay and noise. The inferred V trip shares the two sensors and assumes zero phase sum. There is no independent third sensor or guaranteed shoot-through protection.
- Six open drains and U4 share OC_OK with a 2.2 kΩ pull-up. A low clears U6 asynchronously and removes ARMED from U7 independently of FPGA execution. Verify each trip including overshoot, reset, release and re-arm. Thresholds are fault backstops. A sustained overload below threshold still requires a current and temperature limit.
- R1 and U5 INA241A3 provide signed input current at TP10 and U49 AIN1. Use (volts − V33/2) / 0.050 A with voltage in V and calibrate at zero. Use the ADS1115 ±4.096 V setting and respect pin supply limits. U4 TLV9021 compares against 3.3 × 10/12.49 V for about +19.84 A forward. Regeneration is measurable. Reverse limiting, overvoltage shutdown and energy absorption remain open.
- Update FPGA scaling, explicit arming, timeout, input limiting and temperature derating before use. The historical schematic generator predates these edits. Use the checked-in KiCad sheets as source.

## Current and heat

For sinusoidal space-vector operation define m = 1 at maximum linear modulation. Ideal mean DC current is sqrt(3/2) × m × power factor × phase RMS current. At 15 A and unity power factor that is 9.19 A at half modulation and 18.37 A at full modulation. Include losses and ripple when checking input RMS. The [AMASS XT30PW-M](https://xonstorage.blob.core.windows.net/pdf/3652800_XT30PWF_link.pdf#page=1) lists 15 A rated. Keep a provisional 12 A input RMS ceiling pending measurement. This requires m × power factor below 0.653 at the phase target, with additional margin for losses. Full-speed 15 A operation requires uprating the connector and qualifying the entire input path including R1 and the forward trip. The slow telemetry channel alone cannot enforce RMS ripple limits.

| 24 V, 150 kHz, 100 °C sensitivity case | R026 | R044 |
|---|---:|---:|
| Phase copper at 15 A | 0.657 W | 0.702 W |
| Reduction vs e3a2345 | 26.7% | 24.4% |
| Bridges, phase copper and two shunts | 4.79 W | 7.32 W |
| Lumped thermal budget at 30 K rise | 6.26 K/W | 4.10 K/W |

[thermal.py](thermal.py) replaces the baseline phase resistance in the previous hot resistance scenario. Subtotals exclude FPGA, supplies, input path, capacitor ESR, motor and other losses. The original PWM calculator covers a different scope. A 70 °C motor base and 100 °C planning target leave 30 K for rise. [Transient cases](Thermal.csv) use assumed single-pole responses P × R × (1 − exp(−t/τ)). These are sensitivity calculations, with no measured time constants. See [R026](https://www.ti.com/lit/ds/symlink/lmg2100r026.pdf) and [R044](https://www.ti.com/lit/ds/symlink/lmg2100r044.pdf) for package data. A package thermal metric alone cannot predict this sealed assembly.

## Remaining release work

1. Shorten and scope the protection network. OC_OK branches total 108/106 mm. Check pickup on the Kelvin and comparator routes. Add deterministic power-good inhibit and reset during startup, brownout, USB-only operation and supply restoration. Verify mutual exclusion, dead time, hardware shutdown latency and reference failure response.
2. Review [track lengths](Route-lengths.csv) and [outer trace projections](Return-screen.csv). ADC clock is 45.36/45.77 mm with four vias. USB D− and D+ use different inner layers for part of the run. Route as a controlled pair against the selected stack. Check transition returns, reference bypass placement, REF3 stability, converter capacity and FPGA sequencing from the [prior review](Review-baseline.md). ERC and DRC cannot validate those functions.
3. Check input necks, DC-link impedance, regeneration and ringing. The simple charge estimate at 15 A and 150 kHz requires about 35.4 µF effective for 1 V ripple. Verify biased capacitance and cable inductance before choosing damping. Confirm JLCPCB copper, plating, mask, drilled pads, stencil and the 0.05 mm C41/L40 courtyard gap. Assembly part numbers and cost are provisional.
4. After protection and manufacturing review, qualify each enclosed variant on an instrumented fixture. Record cold and hot base temperatures, per-leg losses, shunt and via temperatures, connector rise, supply ripple and junction estimates. Capture heating and cooling at staged 5/10/12/15 A load points within the input envelope. Compare balanced rotation with worst electrical angle at stall. Fit self and cross-coupled thermal step responses from temperature change divided by known power steps. Derive derating and pulse limits only after measuring equilibrium and transient margins. No bench data or firmware is included.

## Reproduction

Run [KiCad checks](README.md) first. The power-stage checker also verifies physical trip connectivity, filled phase layers, ground trace count and projected plane clearance. Use KiCad Python for exports and Python with NumPy, SciPy, Shapely 2 and Matplotlib for analysis.

```sh
"$KICAD_PYTHON" export_phase.py > phase.json
python3 phase_loss.py < phase.json > Phase-loss.csv
python3 thermal.py
"$KICAD_PYTHON" export_review.py > review.json
python3 review.py < review.json
python3 return_map.py < review.json
```
