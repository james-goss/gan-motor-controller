# Rear cover, cooling and assembly

[Open assembly](renders/open.png) · [Exploded](renders/split.png) · [Fitted](renders/closed.png) · [Mechanical STEP assembly](enclosure/Rear-module.step) · [Carrier](enclosure/Carrier.step) · [Cover](enclosure/Lid.step) · [Editable CadQuery](enclosure/housing.py)

![Exploded rear assembly](renders/split.png)

The repo specifies a frameless motor with a shaft-end magnet, without a frozen part number. This mockup assumes a **60 mm stator** in a **64 mm OD** rear module. The motor is a visual envelope. Replace the example flange with the selected actuator's pilot, fastener and lead details. The rear module adds **13.8 mm** from the illustrative motor flange at Z = −5 to the cover at +8.8. The STEP assembly contains the housing, simplified motor, light pipes, gap pads and nominal screw heads. The [viewer](Viewer.html) adds the selected KiCad board. The model suppresses threads, PCB screws, wires, harness backshells, sealing and bearing details. It has no ingress or vibration rating.

## Interfaces in mm

KiCad centre (100,100). Placement.csv uses X right, Y down in top view. CAD uses X right, Y up, Z toward the rear cover with zero at the nominal PCB underside. Flip the sign of Y when transferring points. The board render has its upper seating plane at Z ≈ 1.595. No deliberate crush or preload is represented.

| Interface | Nominal fit | Verify before tooling |
|---|---|---|
| PCB | 50 mm circular envelope, small flat at X = 24.05, no tab. Ø51.4 carrier bore, three M2 holes on Ø44.3 at 120° | Tolerances, screw heads, insulation from mounting pads, tool clearance and mask |
| Lid | Three outer fasteners on Ø57.6, shallow cooling grooves, separate inner bosses | Actual flange, stiffness, preload, galvanic isolation and machining radii |
| Position sensor | AS5047P on shaft axis, Ø11.2 floor opening, Ø6 × 2 magnet | Modelled magnet face at −2.40 vs IC body face at −1.085, nominal 1.315 gap. Check field strength, die offset, runout and thermal travel |
| Phase harness | U/V/W radius 22.35 with holes at −30°, 0°, +30° from downward radial. Three Ø4.7 passages through the carrier | Route to winding ends with bushings, check bend and strain relief, solder projection and 1.5 mm drill vs actual strands |
| CAN | Left breakout, 8.4 wide. ACH mates from above before the lid goes on | Cable wrap, access with enclosure open and friction retention |
| USB-C | 14.6 wide tunnel at 44° in CAD | Recessed and modelled with a substitute connector. Check the actual plug moulding and insertion depth. Pogo JTAG requires removing the PCB |
| Indicators | Five proposed light pipes on 1.32 pitch, Ø1.04 bores | Check isolation between lenses, stack tolerance and visibility |

## Recessed power entry

The final version removes the outward extension. J1 is one horizontal, keyed [AMASS XT30PW-M](https://www.triopak.fi/files/product/Amass/XT30PW%20SPEC.pdf), with two power pins and two mechanical retention pins. The [board-side STEP model](https://jlcpcb.com/partdetail/AMASS-XT30PWM/C431092) has X from 10.45 to 24.40, Y from −6.65 to +6.65 at the widest lugs and top Z = 6.595. The 9.9 mm front face has corners at R24.897. This leaves just 0.103 mm to the nominal circle. The flat gives 0.35 mm shoulder clearance. Do not assume that every manufactured corner stays within R25. The housing provides additional clearance.

The nominal shell is **5 mm high**, above the earlier 3.5 mm target. A local pocket reaches Z7.3, giving 0.705 mm above the receptacle and at least 0.9 mm of lid web under the grooves. The Ø34 finger scallop centred at X43.6 reduces recess depth to 2.2 mm on axis. The side opening is 14.8 mm wide. Power pin centres are X11.4, Y±2.5. Support pins are X21.4, Y±5.5. All four through holes are supported inside the board. Confirm contact polarity against the moulded key from both sides before any net assignment. Do not infer polarity from footprint numbering.

The [XT30U-F drawing](https://www.china-amass.com/public/upload/20240608/810c62b3f7ace2287989748538eb2a6b.pdf) gives a 10.2 × 5.6 mm overall profile. Centred at Z4.095 it spans 1.295–6.895, inside the nominal relieved channel at 0.55–7.3. This is an envelope check. Actual full engagement, contact wipe, overmould access and removal forces need the real mating pair. Provide mechanical support so insertion loads do not flex the nearby ceramic capacitors. For a strict height limit see the [2.5 mm alternative](round-option/README.md).

## Why the heat path matters more than the angle

The phase holes stay close together. The package pitch grows from 42° to 48°. R026 centres are now 10.58 mm apart, with about 2.31 mm between neighbouring footprint courtyards. R044 centres are 10.74 mm apart. Removing the W shunt, amplifier and filter frees room for the two measured paths, increases the gross copper reserve per bridge from about 43.0 to **50.89 mm²** and removes 0.10 W at 10 A RMS relative to fitting all three 1 mΩ shunts. Rev C had about 113.4 mm² per patch. The centre bridge still has two hot neighbours. Spacing alone cannot establish continuous current.

1. Each top boss spans 4.2 × 5.6 on radius 13.6. A nominal 0.5 mm electrically insulating, compliant interface separates each package from the aluminium lid. The exposed metal areas can be at different potentials. **Never bridge them with bare metal or conductive grease.** See [TI R026 EVM guide, page 9](https://www.ti.com/lit/ug/snvu915/snvu915.pdf). Verify voltage withstand after compression, burrs, contact footprint, permitted package loading and capacitance to the housing.
2. Underneath, three 4.8 × 5.6 bosses on radius 14.8 rise from the carrier to −0.60 with nominal 0.56 mm dielectric pads. Each fits inside its reserved polygon by at least 0.236 mm nominal. Actual contact, via fill, solder finish and stack tolerances are unresolved. The B.Cu polygons are **isolated placeholders**. Do not short VIN, PGND, SW or the chassis. Complete electrically separated paths, vias and mask strategy before claiming heat flow. The R026 concept omits thermal vias. R044 inherits unqualified 0.20 mm thermal drills.
3. An ideal 0.50 mm, 8 W/m·K pad over 23.52 mm² gives 2.66 K/W through the material. Reducing true contact to 12 mm² gives 5.21 K/W. Neither is junction-to-ambient resistance. Spreading, bond-line voids, PCB conduction, case temperature, fastener distortion and motor heat dominate uncertainty. Do not assume that clamping both sides will be safe. Prototype one path at a time and measure compression and board strain.

### Test that resolves the current decision

At 150 kHz, 24 V and assumed 100 °C junction, R026 dissipates roughly 0.53 W per leg averaged over rotation at 10 A RMS. If the local sink were 80 °C, holding a 100 °C engineering target would allow about 37 K/W of total effective rise per leg, including contributions from neighbours referenced to that sink. At 12 A this drops to about 29 K/W. This illustration does not predict the actual sink temperature or use the package's headline thermal resistance as the board resistance.

On a qualified prototype, characterise U, V and W separately with calibrated heating and temperature sensing. Measure the centre temperature rise per watt when either neighbour alone is heated, then measure all three. Fit ΔTᵢ = Σ Rᵢⱼ Pⱼ relative to a measured reference on the actuator. Compare underside only, insulated lid only and combined contact, including a hot motor, still air, stall and repeated braking. Record the shunts, XT30, nearest ceramics, controller, case and encoder error. RT1 only measures local PCB temperature. Correlate it with junction estimates and set derating before increasing current. Moving the shunt inward and the 5 V buck inductor toward the encoder are real costs of the recessed input. Check magnetic error under DC and PWM load, and revisit this placement if necessary.
