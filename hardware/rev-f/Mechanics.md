# The rear cap and connector faces

[Offline assembly viewer](Viewer.html) · [Exploded](renders/split.png) · [Open](renders/open.png) · [Fitted](renders/closed.png) · [STEP assembly](enclosure/Rear-module.step) · [Carrier](enclosure/Carrier.step) · [Lid](enclosure/Lid.step) · [CadQuery source](enclosure/housing.py)

![Fitted rear cap](renders/closed.png)

The 64 mm diameter is retained at the mounting flange only. The 56 mm cylindrical body has a 51.4 mm bore, a **2.3 mm radial wall** and three local fastener ears. A 50 mm PCB has 0.7 mm nominal radial clearance away from ports. The carrier starts at −4.2 mm and the cover ends at +7.8 mm. The resulting **12.0 mm** is measured from the illustrative mounting face and excludes the 2.8 mm adapter flange. With that flange the stack from the stator end is 14.8 mm. The three recessed screw heads represent low-profile hardware. Confirm available head height, counterbore web, grip length and torque.

The 60 mm stator and 64 mm flange are placeholders. Confirm motor pilot, hole pattern, bearing, rear shaft travel, cable bend radius, tooling and mounting before manufacturing. The STEP assembly contains the mechanical parts and example motor. The HTML adds the KiCad board. The screw threads, PCB screws, external mates, strain relief, seals and wiring are omitted.

## Ports

Coordinates in the placement CSV use X right and Y down, relative to the board centre at 100,100 mm in KiCad. CAD reverses Y. Z zero is the nominal PCB underside. Mating planes are nominal and do not include tolerance stack or the plugged-in cable.

| Port | View | Design and remaining fit work |
|---|---|---|
| J4 CAN | [JST PH](renders/canView.png) | [JST PH](https://www.jst-mfg.com/product/pdf/eng/ePH.pdf) S3B-PH-K, 2 mm pitch. Pin 1 CAN H, 2 CAN L, 3 ground. Use PHR-3. Pin row X −21.75 mm, model face X −28.00 mm. The front extends 3 mm beyond the board radius. Corner tips extend slightly beyond the round shell. Opening width 10.4 mm. Check latch and wire access. |
| J3 service | [USB-C](renders/usbView.png) | 44° from DC. A local flat at radial distance 25.38 mm aligns the substitute receptacle with the cover. Opening width 13.2 mm. Check the final shell, overmould, solder tabs, board setback and insertion travel. |
| J1 DC | [XT30](renders/dcView.png) | [AMASS XT30PW-M](https://www.triopak.fi/files/product/Amass/XT30PW%20SPEC.pdf). PCB chord X 24.05 mm, local cover and model face X 24.40 mm, so just 0.35 mm overhang. Nominal front corner radius 24.897 mm. Pin 1 at board Y +2.5 is provisionally VIN. Confirm moulded polarity and actual holes with the physical pair before routing. |
| J101/201/301 | [Board](renders/Rev-F-026-top.png) | Soldered U, V and W on radius 22.35 mm at 30° intervals. Feed through the floor holes into the motor. Check actual wire diameter, grommets, assembly sequence and strain relief. |

The XT30 roof pocket reaches 7.1 mm over a 6.595 mm model, leaving 0.505 mm air and a 0.7 mm nominal roof web. The [XT30U-F](https://www.china-amass.com/public/upload/20240608/810c62b3f7ace2287989748538eb2a6b.pdf) nominal 5.6 mm profile centred at Z 4.095 leaves only 0.205 mm above the mating plug. Check full engagement and shoulder clearance with a printed section. Retention loads must not flex the capacitors. The JST pocket reaches Z 6.9 over a 6.445 mm header. No port is sealed.

## Cooling and feedback

The three bridges use 48° centre spacing, about 10.58 mm apart on R026 and 10.74 mm on R044. Each lid boss is 4.2 × 5.6 mm at radius 13.6 mm with a nominal 0.50 mm insulating pad. Each underside boss is 4.8 × 5.6 mm at radius 14.8 mm with a 0.56 mm dielectric pad inside a reserved copper polygon. The nominal minimum polygon border is 0.236 mm. Keep conductive metal isolated from all live nodes. The model does not verify dielectric rating, compression, flatness or clamp load.

The central 11.2 mm aperture clears a 6 × 2 mm example magnet. Its face at −2.4 mm is about 1.315 mm from the encoder package face. Check field strength at the die, eccentricity and runout over temperature. The five light pipes follow the LED row. Verify optical leakage and carrier clearance with the final assembly.

Before setting any current rating, measure individual and simultaneous heating, including a hot stator, stalled rotor, still air and braking. Record all bridge temperatures, RT1, shunts, connector and encoder error. The centre bridge can absorb heat from both neighbours. Separate the thermal contribution of each side using controlled tests. The [power study](Power.md) is an estimate and provides no measured thermal margin.
