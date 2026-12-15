# Rev G engineering review

[Viewer](Viewer.html) · [R026 schematic](026/Schematic.pdf) · [R044 schematic](044/Schematic.pdf) · [Electrical audit](Features.md) · [Routing comparison](Routing.md) · [Layer plots](Routing.pdf) · [Probe maps](Test-points.pdf)

**Hold fabrication.** R026 is the preferred prototype. Rev G addresses startup, signed bus protection and control routing on the 55 mm six-layer board. The 15 A RMS phase goal is conditional on speed, input current and temperature. Neither variant has a verified operating rating.

![R026 top](renders/Rev-G-026-top.png)

## Verified in CAD

Both layouts have 239 placed references including mechanical and test features. There are 14 additions per board. KiCad 10 reports zero ERC, DRC, unconnected items and schematic parity issues under the project rules. [Netlist checks](check_revision.py) compare with Rev F at 4401870. All existing pin nets are accounted for, including the ADC transfer to bank 14 and I_BUS sheet name change. The PCB connectivity checks cover the actual supervisor outputs, trip latch, probes, gate and logic rails, USB connections, mirrored shunts and phase pours.

The ADC clock now runs 3.324 mm from R8 without a via. All five digital ADC signals and both USB data lines remain on top. L2 and L5 each form a single ground region with no routed signals. [Geometry checks](geometry.txt) cover nominal clearances and selected vertices. KiCad reported wire self-intersection warnings during GLB rendering, so small visual details may be absent. Use KiCad and the [mechanical model](enclosure/Rear-module.step) for dimensions.

The [four-layer phase copper](Phase-loss.md) and cooling geometry carry over from Rev F. The [via list](Via-options.csv) still identifies lands at the thermal interfaces. The model assumes 17.5 µm inner copper, while the KiCad project represents 35 µm. Reconcile that before impedance or thermal signoff.

![Ground map](renders/returns.png)

## Current and heat

For sinusoidal space-vector operation define m = 1 at maximum linear modulation. Ideal mean DC current is sqrt(3/2) × m × power factor × phase RMS current. At 15 A and unity power factor that is 9.19 A at half modulation and 18.37 A at full modulation. Include losses and ripple when checking input RMS. The [AMASS XT30PW-M](https://xonstorage.blob.core.windows.net/pdf/3652800_XT30PWF_link.pdf#page=1) lists 15 A rated. Keep a provisional 12 A input RMS ceiling pending measurement. This requires m × power factor below 0.653 at the phase target, with additional margin for losses. Full-speed 15 A operation requires uprating the connector and qualifying the entire input path including R1 and both current trips. The slow telemetry channel alone cannot enforce RMS ripple limits.

| 24 V, 150 kHz, 100 °C sensitivity case | R026 | R044 |
|---|---:|---:|
| Phase copper at 15 A | 0.657 W | 0.702 W |
| Reduction vs e3a2345 | 26.7% | 24.4% |
| Bridges, phase copper and two shunts | 4.79 W | 7.32 W |
| Lumped thermal budget at 30 K rise | 6.26 K/W | 4.10 K/W |

[thermal.py](thermal.py) replaces the baseline phase resistance in the previous hot resistance scenario. Subtotals exclude FPGA, supplies, input path, capacitor ESR, motor and other losses. The original PWM calculator covers a different scope. A 70 °C motor base and 100 °C planning target leave 30 K for rise. [Transient cases](Thermal.csv) use assumed single-pole responses P × R × (1 − exp(−t/τ)). These are sensitivity calculations, with no measured time constants. See [R026](https://www.ti.com/lit/ds/symlink/lmg2100r026.pdf) and [R044](https://www.ti.com/lit/ds/symlink/lmg2100r044.pdf) for package data. A package thermal metric alone cannot predict this sealed assembly.

## Remaining release work

1. **Independent circuit review.** Verify symbol pinouts, matched divider tolerances, actual regulator suffixes, reset release, all supply sequences and FPGA configuration. Review fault timing with sensor recovery and OC_OK loading. Test USB-only power, gate supply removal, retained RUN, forced brownouts, loss of configuration and recovery without unintended re-arm. A rail supervisor cannot establish PWM mutual exclusion. Define and verify dead time and command timeout.
2. **Regeneration and input protection.** The nominal ±19.84 A input trips and 28.24 V bus reset are backstops. Choose a source or external brake capable of absorbing the rotor energy. Check fuse, polarity protection, hot plug, cable inductance and input necks. At 15 A and 150 kHz the simple charge estimate needs 35.4 µF effective for 1 V ripple. Check bias, ESR and ringing on the assembled unit.
3. **Rev G.1 sourcing and DFM.** Resolve all 75 component groups per variant, exact MPNs, LCSC availability, approved substitutes and DNP lists. Review the 0.125 mm FPGA breakout, J3 locating holes, R044 drilled pads, stencil and mask, thermal pad clearance and header access. Confirm double-sided assembly, the final stack, rail widths and USB impedance and skew with JLCPCB. Placement.csv is a design export. No production CPL, Gerbers or purchase BOM are released.
4. **Bring-up and qualification.** Validate the proposed ADC reassignment in Vivado and an inhibited test image. Scope reference settling, shunt polarity, gate command timing, switch overshoot and all individual trip inputs. After electrical signoff, measure equilibrated and transient temperatures at 5, 10, 12 and 15 A within the input envelope. Include hot stator, low speed and worst stall angle. Derive speed, temperature and pulse derating from measurements. No prototype or firmware measurements were available.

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
