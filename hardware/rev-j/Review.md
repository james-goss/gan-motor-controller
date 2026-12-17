# Rev J engineering review

**[Current PWM assignments, USB study, surge limits and thermal qualification](Qualification.md)**

[Viewer](Viewer.html) · [R026 schematic](026/Schematic.pdf) · [R044 schematic](044/Schematic.pdf) · [Electrical audit](Features.md) · [Routing comparison](Routing.md) · [Layer plots](Routing.pdf) · [Probe maps](Test-points.pdf)

**Hold fabrication.** See the [simplification and restart checks](Features.md) before considering the unsupervised 3.3 V rail. R026 is the preferred prototype. Rev J targets a 10S battery at 36 V nominal, 42 V charged and **15 A continuous DC input**. R026 uses a [100 V buck with unresolved load margin](Buck.md) and the battery may reject braking energy. [Read the required system protections and limits](Power.md). Neither variant has a verified operating rating.

![R026 top](renders/Rev-J-026-top.png)

## Verified in CAD

R026 has 236 and R044 has 229 placed references including mechanical and test features. KiCad 10 reports zero ERC, DRC, unconnected items and schematic parity issues under the project rules. [Netlist checks](check_revision.py) verify the PWM pin changes and regulator population delta against Rev I. Both designs keep the ADC on bank 14. The PCB connectivity checks cover the gate and bus monitor outputs, trip latch, probes, gate and logic rails, USB connections, mirrored shunts and phase pours.

The ADC clock now runs 3.324 mm from R8 without a via. All five digital ADC signals and both USB data lines remain on top. L2 and L5 each form a single ground region with no routed signals. [Geometry checks](geometry.txt) cover nominal clearances and selected vertices. KiCad reported wire self-intersection warnings during GLB rendering, so small visual details may be absent. Use KiCad and the [mechanical model](enclosure/Rear-module.step) for dimensions.

The [four-layer phase copper](Phase-loss.md) has shorter U/W output runs. The cooling geometry is unchanged. The [via list](Via-options.csv) still identifies lands at the thermal interfaces. The model assumes 17.5 µm inner copper, while the KiCad project represents 35 µm. Reconcile that before impedance or thermal signoff.

![Ground map](renders/returns.png)

## Current and heat

The [10S study](Power.md) separates connector current from motor phase current. At the 15 A battery target, allow 540 W nominal or 630 W fully charged at the input.

| 125 kHz, 12 A RMS phase, hot sensitivity | R026 | R044 |
|---|---:|---:|
| Phase copper | 0.341 W | 0.361 W |
| Bridges, phase copper and two phase shunts at 36 V | 3.43 W | 4.91 W |
| Same subtotal at 42 V | 3.67 W | 5.09 W |
| Separate input copper and DC shunt at 15 A | 1.13 W | 1.09 W |

[Thermal scenarios](Thermal.csv) apply an assumed single time constant to the bridge and phase subtotal. At 42 V, including the separate 15 A DC path estimate gives 4.74 W or 6.18 W before connector, regulator, logic, capacitor and other losses. Measure with the motor hot. No thermal constant or continuous rating has been verified.

## Remaining release work

[Extra 0.20 mm spacing screen](Routing.md#10s-voltage-clearance-review) flags six pairs per board. The tightest gap is 0.15 mm. Review suitability for the actual operating environment.

1. **Independent circuit review.** Verify symbol pinouts, matched divider tolerances, actual regulator suffixes, reset release, all supply sequences and FPGA configuration. Review fault timing with sensor recovery and OC_OK loading. Test USB-only power, gate supply removal, retained RUN, forced brownouts, loss of configuration and recovery without unintended re-arm. A rail supervisor cannot establish PWM mutual exclusion. Define and verify dead time and command timeout.
2. **Regeneration and input protection.** Complete the [external protection design](Power.md) and verify U40 remains below the 54 V design ceiling. Test full charge, BMS opening and regenerative overshoot. Qualify the XT30 contacts and independently limit mean and RMS input current.
3. **Rev J.1 sourcing and DFM.** Review the [R026 quote package](rfq/README.md) including the new U45 single-image flash. Resolve all 74 design groups per variant, exact MPNs, LCSC availability, approved substitutes and DNP lists. Review the 0.125 mm FPGA breakout, J3 locating holes, R044 drilled pads, stencil and mask, thermal pad clearance and header access. Confirm double-sided assembly, the final stack, rail widths and USB impedance and skew with JLCPCB. Placement.csv is a design export. No production CPL, Gerbers or purchase BOM are released.
4. **Bring-up and qualification.** Validate the proposed ADC reassignment in Vivado and an inhibited test image. Scope reference settling, shunt polarity, gate command timing, switch overshoot and all individual trip inputs. After electrical signoff, measure equilibrated and transient temperatures at 5, 10, 12 and 15 A within the input envelope. Include hot stator, low speed and worst stall angle. Derive speed, temperature and pulse derating from measurements. No prototype or firmware measurements were available.

## Reproduction

Run [KiCad checks](README.md) first. The power-stage checker also verifies physical trip connectivity, filled phase layers, ground trace count and projected plane clearance. Use KiCad Python for exports and Python with NumPy, SciPy, Shapely 2 and Matplotlib for analysis.

```sh
"$KICAD_PYTHON" export_phase.py > phase.json
python3 phase_loss.py < phase.json > Phase-loss.csv
python3 sweep.py
python3 thermal.py
"$KICAD_PYTHON" export_dc.py > dc.json
python3 dc_loss.py < dc.json > DC-loss.csv
"$KICAD_PYTHON" export_review.py > review.json
python3 review.py < review.json
python3 return_map.py < review.json
```
