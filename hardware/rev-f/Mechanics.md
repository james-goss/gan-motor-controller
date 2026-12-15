> **Earlier routing study at e3a2345.** See the [current review](Review.md) for updated placement, sensing, protection, ground layers, copper, thermal assumptions and open issues. Linked plots and data files now show the new routing.

# Ø60 mm rear cap and motor

[Viewer](Viewer.html) · [Exploded](renders/split.png) · [Open](renders/open.png) · [STEP assembly](enclosure/Rear-module.step) · [Carrier](enclosure/Carrier.step) · [Lid](enclosure/Lid.step) · [Mount ring](enclosure/Mount-ring.step) · [CadQuery source](enclosure/housing.py)

![Fitted assembly](renders/closed.png)

## Cylindrical stack

The illustrative motor, adapter ring, carrier and cover share a **60 mm outside diameter**. A 55.8 mm bore leaves a 2.1 mm radial wall and 0.4 mm nominal radial PCB clearance. The cover and carrier measure **11.65 mm across the entire controller**, measured from the ring face. The proposed 2.0 mm adapter brings the maximum extension from the stator to 13.65 mm. The flat lid replaces the previous 9.95 mm central section and 11.65 mm connector hood. The maximum extension stays the same. The PCB remains nominally 55 mm across. The three connector mouths extend past the local board edge but remain inside the cylindrical envelope.

The M2 screws share H1–H3 on a 49.3 mm pitch circle. Their 3.88 mm example heads sit 0.06 mm below the cover surface in 4.22 mm counterbores. The 4.8 mm insulating spacers bear on the PCB mounting areas. Check the 0.43 mm counterbore floor, clamp loads, insulation, screw length, thread depth, preload and the actual motor pilot before machining. The rendering omits screw shafts and threads. The ring includes three lead holes aligned to U, V and W. The STEP file shows the mechanical assembly. The interactive viewer adds the selected KiCad board.

### Uniform profile

![Controller by itself](renders/case.png)

Select **Enclosure only** in the viewer. The carrier, lid, light pipes, contacts and PCB remain visible. **With motor** restores the illustrative motor and mounting ring. **Side** looks directly at the ports.

The lower floor is now at −2.95 mm with a 0.90 mm web. Optional C3 and C4 extend to about −2.585 mm, leaving 0.365 mm nominal. The main ceiling is at +6.40 mm and the top at +7.80 mm. The three top bosses now extend down to the same pad plane as before. Light pipes and spacers are 1.70 mm longer. The USB, PH and XT30 openings, internal XT30 recess and decorative flutes retain local relief. The copper and motor interfaces have not moved.

The adapter thickness and example shaft extension are assumptions. Check the proposed 2.0 mm ring for usable thread engagement and confirm the motor drawing before machining. Keep the encoder magnet face at −2.40 mm relative to the board. Check component maxima, solder protrusions, insulation, runout, tolerance stack and lid deflection. Nominal mesh samples cannot certify the fit of actual hardware.

## Connector fit

![USB-C close-up](renders/usbView.png)

The optional `python3 ports.py --solids` check compares selected mesh vertices including all three ports with the actual lid and carrier STEP files. Both variants passed. The check samples vertices and does not test every triangle or the mating plugs.

The radial dimensions below are measured from the shaft. Each overhang is measured on the connector centreline. The final column gives the smallest nominal gap between the projected connector mesh vertices at the wall and the rounded opening. It is a geometric estimate for the unmated board.

| Port | Opening W × H | PCB edge | Face | Overhang | Minimum gap |
|---|---:|---:|---:|---:|---:|
| [J4 · JST PH](renders/canView.png) | 8.60 × 5.55 | 27.50 | 29.65 | 2.15 | 0.338 |
| [J3 · USB-C](renders/usbView.png) | 9.64 × 3.86 | 25.75 | 28.225 | 2.475 | 0.267 |
| [J1 · XT30](renders/dcView.png) | 10.90 × 6.10 | 26.80 | 28.38 | 1.58 | 0.481 |

All dimensions are in mm. The underside of the board is Z = 0. The CSV uses X right and Y down from the board centre. CAD reverses Y. The case splits through USB centre height at Z = 3.325 so the cover can lift over the connectors.

- **CAN** uses a [JST PH](https://www.jst-mfg.com/product/pdf/eng/ePH.pdf) S3B-PH-K header with PHR-3 housing. Pins 1, 2 and 3 are CAN H, CAN L and ground. The opening narrows from 10.4 to 8.6 mm. The 7.9 mm model has 0.35 mm side gaps. The side-entry PH at 27.25° sits between DC at 0° and USB at 53.25°. Rev E used a smaller ACH with a different mating plug. Verify simultaneous cable insertion, removal, strain relief and bend radii with real overmoulds.
- **USB-C** uses the [GCT USB4105](https://gct.co/files/drawings/usb4105.pdf) footprint and model at 53.25°. The 5.6 mm wide relief between the shield anchors has 0.6 mm internal radii. The centreline recess in the PCB accounts for 1.75 mm of the overhang. The mouth projects 0.725 mm beyond the uncut 27.5 mm radius. A rounded 12.4 × 5.9 mm outer pocket reaches radius 28.54, leaving the mouth 0.315 mm behind its local shoulder. The nominal remaining wall there is 0.64 mm. Check plug insertion depth, overmould size and wall stiffness with the selected cable.
- **DC** uses the [AMASS XT30PW-M](https://www.triopak.fi/files/product/Amass/XT30PW%20SPEC.pdf) advanced by 2.88 mm from the compact board. The old flat allowed overhang while supporting the mounting holes. A complete circle at the new position would give 0.88 mm. An 8 mm wide shallow curved relief between the retention holes increases this to 1.58 mm, up from 1.45 mm. The rear capacitors and the mounting hole copper limit further movement. Its face is 1.62 mm behind the outermost cylinder tangent. The opening fits the narrower nose and hides the retention ears. A nominal [10.2 × 5.6 mm mating plug](https://www.china-amass.com/public/upload/20240608/810c62b3f7ace2287989748538eb2a6b.pdf) has 0.35 mm lateral and 0.25 mm vertical clearance per side before corner, tolerance and alignment effects. Confirm full travel, grip access and polarity on real hardware. Pin 1 is provisionally VIN.

## Acceptance checks

[Geometry report](geometry.txt) · [Board checks](verify.py) · [Port checks](ports.py)

Do not tighten the openings further without a measured stack. For example, a combined 0.20 mm shift toward the closest USB corner consumes most of the 0.267 mm nominal gap. The board has 0.4 mm radial play in the bore before location by the fasteners. Control position relative to the port datums and check rotation, PCB thickness, solder height, finish and lid alignment. Test both shell halves and actual plugged cables together before freezing dimensions. The assembly is unsealed. Harnesses, plug bodies, bearing details and motor-specific attachment remain illustrative or omitted.

## Cooling and feedback

The three bridges use 48° centre spacing, about 10.58 mm apart on R026 and 10.74 mm on R044. Each lid boss is 4.2 × 5.6 mm at radius 13.6 mm with a nominal 0.50 mm insulating pad. Each underside boss is 4.8 × 5.6 mm at radius 14.8 mm with a 0.56 mm dielectric pad inside a reserved outline on Dwgs.User. All three reserves now measure 50.89 mm² each with a nominal minimum boss margin of 0.236 mm. Check actual copper coverage, heat spreading and shunt clearance before fixing the cooling design. Keep conductive metal isolated from all live nodes. The model does not verify dielectric rating, compression, flatness or clamp load.

The central 11.2 mm aperture clears a 6 × 2 mm example magnet. Its face at −2.4 mm is about 1.315 mm from the encoder package face. Check field strength at the die, eccentricity and runout over temperature. The five light pipes follow the LED row. Verify optical leakage and carrier clearance with the final assembly.

Before setting any current rating, measure individual and simultaneous heating, including a hot stator, stalled rotor, still air and braking. Record all bridge temperatures, RT1, shunts, connector and encoder error. The centre bridge can absorb heat from both neighbours. Separate the thermal contribution of each side using controlled tests. The [power study](Power.md) is an estimate and provides no measured thermal margin.
