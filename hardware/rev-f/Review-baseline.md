> **Earlier routing study at e3a2345.** See the [current review](Review.md) for updated placement, sensing, protection, ground layers, copper, thermal assumptions and open issues. Linked plots and data files now show the new routing.

# Rev F design review · 55 mm PCB / 60 mm drive

[Interactive enclosure](Viewer.html) · [Copper layers](Routing.pdf) · [Schematic and protection](Features.md) · [Test points](Test-points.pdf) · [Current model](Power.md)

**Hold fabrication and powered tests.** The first-pass routing meets the committed KiCad rules. There are material return-path, protection and power-up issues to resolve. The enclosure is updated. Both electrical designs remain at the routed baseline so the alternatives below can be compared directly. No FPGA bitstream, measured thermal impedance, controlled-impedance coupon or assembled prototype was available.

## 1. Ground and routing

![L5 ground and rear trace crossings](renders/returns.png)

Orange shows traces on L5. Pink marks projected overlap with different-net rear signal copper, including possible edge overlaps. Pale green marks the intentional phase windows. Small white holes include via antipads. These are geometry tests. A crossing does not establish that a malfunction occurs.

| Measurement | R026 | R044 |
|---|---:|---:|
| L2 routed traces | 0 | 0 |
| L5 routed nets | 4 | 7 |
| L5 routed length | 41.25 mm | 66.45 mm |
| L5 ground regions in that layer | 1 | 2 |
| Area of intentional switch windows | 208.4 mm² | 203.1 mm² |

On R044 the small 1.66 mm² patch near the north edge of U10 touches one ground via. The board still has DC ground continuity. A fast edge on the rear wants a nearby AC return path. A long slot can force that current around the end or through vias to another reference, adding loop inductance, crosstalk and radiation. [TI routing guidance](https://www.ti.com/lit/an/slla414a/slla414a.pdf).

**Make L2 and L5 dedicated ground references in the next pass**, with the power-stage windows retained. Freeze the windows and the local DC and gate loops first. Move the following nets to the outer faces over ground, or to short L3/L4 corridors referenced to adjacent ground where they leave a wide supply path. Use ground stitching beside layer changes, outside the switch windows. Stitching at either side of an unavoidable slot helps only if there is a short continuous path on the other plane.

- **R026** — Move ENC.CLK out from under the U42 feedback network at about (−6.7, −11.6) mm. Move PWM.W_H away from CAN_TX at (+12.35, −4.6). Remove the SYS5 crossing beneath the U42 switch circuit and relocate JTAG.TMS. PWM.W_H has 48.32 mm of segments and five vias versus 25.27 mm and two for W_L. Prefer closer FPGA assignments for the phase commands after verifying pin restrictions.
- **R044** — Remove JTAG.TCK and TMS beneath ADC.A, ADC.CS and ENC.DO. Move UART_RX away from the asynchronous OC_OK line near (0, −19.4). Move CLK100, ADC.DI, CAN_TX and RUN off L5. The encoder clock is 42.18 mm with six vias. Constrain actual sampling delay, including both clock and data.
- **Both** — The screening found no direct overlap of rear USB data copper with L5 traces. The USB pair still separates and changes layers. Reorient U46 and U47 as a group to put the D+/D− pins facing J3. Keep the reversible connector stubs short, run through the ESD device, then route the pair together on one reference. Confirm impedance and pair skew on the ordered stack. Segment sums include branches and do not measure skew. Move C88/C89 to the corresponding supply pins and shorten the crystal loop.

[Track totals](Route-lengths.csv) · [Return screen](Return-screen.csv). The last column measures outer track area over the same-side inner routed copper buffered by 0.20 mm. It includes same-net transitions. Off-plane area also includes normal via clearances, pad escapes and deliberate windows. The map marks different-net physical projections only. Coordinates use the board centre and positive Y down in a front view.

## 2. Phase layers and vias

The load path closes through other motor phases in normal three-wire operation. The local high-frequency commutation loop closes through the bridge and its DC-link capacitors. Preserve a close ground return beneath the VIN loop while excluding unrelated planes beneath SW copper. This follows [R026 §8.4](https://www.ti.com/lit/ds/symlink/lmg2100r026.pdf#page=19) and [R044 §8.4](https://www.ti.com/lit/ds/symlink/lmg2100r044.pdf#page=19). Ground under SW would conduct displacement current proportional to capacitance times dV/dt. The shunt output follows almost the same voltage swing. Keep each side of each shunt on its own net.

Same-net fills within existing windows can add conductance without enlarging the projected switch footprint. Extra copper still changes edge coupling, current distribution and heat flow. A via barrel close to the source may take more current because the first inner foil is close to the device.

**Geometry comparison at 12 A RMS per phase**, 100 °C copper, excluding shunt elements. Each cell shows total three-phase copper loss and the highest single barrel-section RMS current.

| Conducting layers | R026 | R044 |
|---|---:|---:|
| L1 + L4 + L6 as routed | 582 mW / 2.41 A | 603 mW / 2.69 A |
| Same, two more vias per phase | 530 mW / 2.34 A | 553 mW / 2.25 A |
| Add L3 within existing windows | 499 mW / 2.41 A | 515 mW / 3.13 A |
| Add L3 and two vias per phase | 455 mW / 2.53 A | 474 mW / 2.71 A |
| All six layers locally | 405 mW / 2.86 A | 416 mW / 4.25 A |
| All six and two vias per phase | 369 mW / 2.91 A | 384 mW / 3.89 A |

**First prototype candidate** — Try L3 plus redistributed transfer vias inside the existing phase windows. This saves about 0.13 W at 12 A in each design with comparable worst-barrel current. Review the L3 bus necks before adopting. All six foils save another 0.09 W or so, but the R044 barrel concentration needs attention. The rear amplifier branches still extend beyond the power windows. Reposition U103/U203 for shorter paired pickoffs on the resistor contacts before making the pours larger. Avoid routing the sense branch through a current-carrying via. Keep the mirrored power placements.

[Candidate via centres](Via-options.csv) · [Per-path estimates](Phase-options.csv). The six additional 0.55/0.30 mm land/drill pairs passed refill and clearance checks on scratch copies of each current board. Five R026 lands and all six R044 lands intersect a rear thermal reserve. Confirm dielectric pads, fill, finish and flatness or move these sites. No extra vias were added to the release files.

The added layers are modelled shapes. They still need KiCad implementation and DRC. The solver clips L4 copper to existing windows and removes other-net obstacles with margin. It assumes 35 µm outer and 17.5 µm inner copper, depths 0/0.13/0.55/1.05/1.47/1.60 mm, 20 µm barrel plating and a 0.05 mm grid. The finer 0.025 mm [baseline](Phase-loss.md) gives 574 and 594 mW. Compare options at equal pitch. There is no three-dimensional electromagnetic or thermal solution here.

## 3. Estimated operating current

**Planning target for continuous balanced rotation** — about **10 A RMS per phase on R026** or **8 A RMS on R044**. Those correspond to 14.1 and 11.3 A sinusoidal peaks before ripple. They are conditional engineering targets. There is no verified continuous, stall or burst rating. Do not use the numeric targets as a test procedure or protection setting.

At 24 V and 150 kHz, assume a 100 °C junction and copper. For a higher-resistance sensitivity case use the mean of the two specified maximum 25 °C channel resistances with the approximate typical hot multipliers from [Power.md](Power.md). Add the 0.025 mm phase copper model and two nominal 1 mΩ shunts. For phase RMS current I in amperes the estimated subtotal in watts is

- R026 — 0.01880 I² + 0.0336 I + 0.297
- R044 — 0.03052 I² + 0.0336 I + 0.177

| Phase RMS | R026 subtotal | R044 subtotal | Ideal DC average at full linear SVPWM, unity PF |
|---|---:|---:|---:|
| 8 A | 1.77 W | 2.40 W | 9.80 A |
| 10 A | 2.51 W | 3.56 W | 12.25 A |
| 12 A | 3.41 W | 4.98 W | 14.70 A |

I allocated an illustrative 2.5 W to that subtotal, yielding 9.97 and 8.19 A. The allocation is a design assumption. Even with a 70 °C motor-side sink, a 30 °C rise at 2.5 W would require a lumped thermal path of about 12 °C/W or better before allowing for other heat. Verify each device and contact separately. The model excludes input copper and shunt, contacts, logic, converters, dynamic resistance, AC crowding and the motor. A nominal 1 mΩ bus shunt adds 0.144 W at 12 A RMS DC input. The flat lid has no measured thermal advantage.

The [XT30PW-M specification](https://xonstorage.blob.core.windows.net/pdf/3652800_XT30PWF_link.pdf#page=1) lists 15 A rated. At high modulation 12 A phase RMS already implies 14.70 A average input before losses and ripple. I would plan around a separate **12 A input RMS design target** until temperature and harness tests establish headroom. That provisional target limits full-modulation phase current to less than 9.8 A at unity power factor once losses are included. At low speed the DC average can be far below phase current. At stall the heat can concentrate in one leg. Nominal bus trip is 19.9 A forward and does not protect the connector against sustained overload or the phases against all faults.

## 4. Circuit and placement priorities

1. **Protection before energising.** Group U5, U4, U6 and U7 near the input shunt. The U5-to-U4 and U4-to-U6 pad spans are 12.75 and 39.42 mm. OC_OK sums to 76.9/87.6 mm including branches. Provide hardware reset and power-good inhibit through FPGA start, brownout, USB-only operation and motor supply restoration. Require explicit re-arm. Add fast phase fault coverage, a bidirectional bus limit, independent overvoltage handling and input protection. Verify shutdown latency, reset states, dead time and mutual exclusion. See [protection gaps](Features.md).
2. **Reference and ADC.** U20 pins 3 and 6 are 5.24 and 6.31 mm from their C72/C73 reference pads. Place these at their own pins and return to the matching reference grounds. Move C74/C75 close to AVDD/DVDD. R60/R61 join C21, C72 and C73 for 30 µF nominal on REF3030. Check stability, effective capacitance, startup and settling against the [reference](https://www.ti.com/lit/ds/symlink/ref3030.pdf#page=15) and [ADC](https://www.ti.com/lit/ds/symlink/ads7853.pdf) requirements. Confirm external reference mode before conversion. Calibrate polarity and offsets for U and W and reconstruct V from simultaneous samples.
3. **Rail sequencing and capacity.** U42/U43 both enable from SYS5. U44 derives AUX18 from V33, which also powers FPGA I/O. This does not guarantee [AMD's preferred startup order](https://docs.amd.com/r/en-US/ds189-spartan-7-data-sheet/Power-On/Off-Power-Supply-Sequencing). Verify ramp-time and rail differential limits, configuration current and GPIO states. The [LMR16006](https://www.ti.com/lit/ds/symlink/lmr16006.pdf) 600 mA source provides only about 3 W at 5 V for all gate and downstream loads. Check bias at each GaN VCC pin, supply drops, SYS5 headroom, peak loads and USB backfeed. Use a real FPGA power estimate and timing constraints. No FPGA implementation has been validated.
4. **DC-link and drive.** Keep local ceramics and the input shunt. The eight main capacitors total 80 µF nominal plus 20 µF optional. At 10 A and 150 kHz the charge model needs 23.6 µF effective for 1 V ripple. Confirm bias and ESR with actual part numbers. A 32 µF effective bank stores only 3.33 mJ more at 28 V than at 24 V. Define a regenerative sink and verify overshoot. Keep a series input inductor out until cable resonance and damping are characterised. Check the [PWM sweep](Power.md) against measured motor inductance.
5. **Manufacturing and fit.** Keep the 55 mm PCB and 60 mm housing. Resolve the 0.05 mm C41/L40 courtyard margin and allow for assembly tolerance around U10/J3. Request a [JLCPCB process review](https://jlcpcb.com/capabilities/Capabilities?type=1) of the actual six-layer stack, local 0.125 mm clearance, drilled GaN pads on R044, solder-mask webs, stencil, microsection and X-ray requirements. Verify motor lead insulation and strain relief at the three exits. Validate shaft gap, encoder alignment and thread engagement on the 2 mm example adapter. These are CAD dimensions only.
6. **Usability.** Keep the grouped ports and flush fasteners. Add engraved DC polarity, CAN H/L/GND order and a pin-1 mark, and a visible termination indicator or accessible jumper instead of a buried DNP resistor for field use. Keep default termination off except at an endpoint. Review CAN connector ESD and spare space for a second bus connection if daisy-chaining matters. Make external JTAG isolation selectable. The red LED currently also means disarmed. Separate that from a stored fault code. Add firmware telemetry for both phase readings, reconstructed V, input current, voltage, temperature, reset cause and communications timeout. Verify cable access with all three plugs fitted and the enclosure mounted.

The [probe map](Test-points.pdf) covers the 14 existing points. Add a close return for OC_OK and expose ARM and a buffered reference measurement for fixture access. Keep high-dV/dt stubs out of the logic area.

## Reproduce

Run from this folder after refilling both boards. Use KiCad 10 Python for export and Python with NumPy, SciPy, Shapely 2.1 and Matplotlib for analysis. The screen reads the two boards without changing them.

```sh
"$KICAD_PYTHON" export_review.py > review.json
python3 review.py < review.json
python3 return_map.py < review.json
```
