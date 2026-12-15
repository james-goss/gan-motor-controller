> **Earlier routing study at e3a2345.** See the [current review](Review.md) for updated placement, sensing, protection, ground layers, copper, thermal assumptions and open issues. Linked plots and data files now show the new routing.

# Rev F routing review

**Current layout — Ø55 mm PCB inside an illustrative Ø60 mm motor and cover.** See [all six copper layers, the rear placement comparison and the loss chart](Routing.pdf) and [phase current calculations](Phase-loss.md). Both variants have complete first-pass connectivity under the committed project rules. Electrical and mechanical qualification remain open. Do not order or energise them.

## Schematic review

The remote pull heads available for inspection were #1–3, covering the plan, early mock-up and round board. The matching redraw was on `hw/rev-f-schematic-style` at 74e267a. The routing branch combines that redraw with fea081c, retaining the later USB4105 footprint and symbol mapping. The merged design has 13 subsheets plus the root. Restored the power symbol library association and excluded H1–H3, J7 and the three internal phase lands from the assembly BOM. These remain on the board.

Compared netlists by reference and pin membership on each variant against fea081c. All 197 references and 273 nets including isolated unused pins matched after accounting for 94 renamed nets. Values, packages and DNP selections matched. [Pins.csv](Pins.csv) includes old aliases and present KiCad names. This checks for redraw regressions only. The protection and component questions in [Features.md](Features.md) remain open.

## What fits

| Motor and cover | PCB | Ideal disc area per face | Status |
|---|---|---:|---|
| Ø55 mm | Ø50 mm | 1,963.5 mm² | Previous compact layout at febc230 |
| Ø60 mm | Ø55 mm | 2,375.8 mm² | Current CAD |

The extra 412.3 mm² per face (+21%) is a ring at the perimeter. Connector reliefs, mounting holes, connector access, bearing geometry and thermal contacts reduce usable space. The current tightest checked courtyard gap is only 0.050 mm between L40 and C41. It is a placement margin, not electrical clearance. The nominal connector gaps are in [geometry.txt](geometry.txt).

Six placements moved from rear to front. The CH347F USB bridge U46 occupies the upper arc alongside C88, C89 and C90. R76 and R77 join R75 in a row near the USB protection device U47. U47 moved closer to J3. The crystal and load capacitors moved to the rear of the upper arc. L40 and C41 shifted toward U40. Check the converter loop and magnetic coupling, particularly with the adjacent ADC and encoder. R74 moved clear of the CAN supply escape and C1004 moved to release FPGA fanout space. The front LED row and all three power stages stayed fixed.

XT30, side-entry JST PH and USB-C sit at 0°, 27.25° and 53.25°. The J1–J4 and J4–J3 courtyard gaps are 0.157 and 0.139 mm. J3 clears U10 by 0.090 mm. Check all three mated plugs together before release. U48 and JP1 follow J4. Both CAN lines connect on B.Cu to the termination and transceiver. Logic and supply pins are routed. Check the USB escape and U40 switching loop.

U6 and U7 with their local parts occupy the previous CAN sector on the left. TP8 and TP14 moved with the enable circuit. Verify the RUN and interlock paths during timing review. C2 sits beside R1. The rear FPGA bypass field stays compact.

The M2 axes moved to a 49.3 mm pitch circle. Confirm the motor drawing, rotor clearance and encoder gap. The three bridge positions, cooling contacts, 30° phase exits and front indicator row stay fixed. Added perimeter area by itself gives no reliable increase in continuous current.

## Copper in this pass

| KiCad 10.0.8 check | R026 | R044 |
|---|---:|---:|
| Initial open items | 499 | 499 |
| Before FPGA power routing | 372 | 362 |
| After FPGA power routing | 227 | 218 |
| Before signal routing | 175 | 174 |
| Open items after refill | 0 | 0 |
| Other DRC / schematic parity / ERC violations | 0 / 0 / 0 | 0 / 0 / 0 |
| Track segments / through vias | 2413 / 495 | 2452 / 477 |

Open counts are KiCad ratsnest items. They do not measure percentage completion. See the individual JSON reports linked in the [project index](README.md).

- L1 and L6 carry local routes. L2 is the primary GND plane. L5 contains a GND fill and escape traces, including signals under U10. L3 distributes BUS and CORE separately. L4 has separate V33 and AUX18 pours. L2, L3 and L5 have windows beneath the phase paths. L4 carries five separate phase polygons outside the logic planes.
- Shifted C101/C201/C301 by 0.245 mm and reoriented local passives. Each of the six AND-output to bridge-input links uses one via. Surface lengths excluding the barrel are 2.77–3.11 mm on R026 and 3.33–3.48 mm on R044.
- Connected local bootstrap loops and supply bypasses, some ADC filter, regulator, LED and CAN termination links, and ground returns. Thermal outlines on Dwgs.User reserve space only.
- The last pass used grid-based routing with repeated congestion resolution, hand adjustments around U10 and U46, and local widening of supply traces where clearance permitted. Some supply segments still neck down to 0.15 mm. The six-layer stack and through-via process remain unchanged.

## Release review

[Track sums and via counts](Route-lengths.csv) come from [route_metrics.py](route_metrics.py). The sums include branches, exclude barrel length and copper traversed in pours, and cannot establish propagation delay.

1. Verify USB with the ordered dielectric stack. D+ and D− change layers and do not follow a continuously coupled path. R026 uses two and three vias respectively. R044 uses two each. Review the Type-C reversible branches, protection placement, return vias, impedance and skew. Retune before release.
2. Check L5 reference interruptions, especially near U10. Signal routes also interrupt the L3 and L4 power fills. Review the 100 MHz clock, JTAG, PWM, enable and ADC timing. The R026 W high command has 48.3 mm of segments and five vias. Assess actual delay and noise at the driver.
3. Validate current density and drop at rail necks, the regulator input and bootstrap loops, bus ripple, thermal interfaces and clearance to the enclosure. Assess fabrication and assembly tolerances on the actual stack. Resolve the [protection review](Features.md) before powered testing.

## DC link and phase routing

Pages 1–3 of [Routing.pdf](Routing.pdf) show R026. Pages 4–6 show R044. Both use the same layer assignments. The DC bus benefits from broad overlapping supply and return paths. Excess switched copper adds capacitance to nearby planes and can inject noise at each edge, so the L4 polygons follow the outer paths. Each side of each shunt has its own net and independent transitions. Avoid expanding the switch nodes into the logic sector.

| Path | Copper |
|---|---|
| DC input | J1 to R1 on VIN, with D1 across the input. Six 0.55/0.30 mm vias take the post-shunt BUS to the L3 trunk. U5 has separate sense routes near R1. Verify pickup error at the two-terminal shunt. |
| Bridge supplies | Front BUS and PGND polygons couple the local DC-link capacitors to each bridge. L2 and L5 provide the shared ground return. |
| U | U101 via four bridge vias to rear R110, then J101. |
| V | U201 to eight vias on R026 or six on R044, direct to J201. |
| W | U301 via five bridge vias to rear R210, then J301. |

**Earlier driver return change, before the shunt swap.** Comparing exported netlists found exactly 15 pin assignments changed on each board. Each bridge now has two local returns, bringing the count to 279 nets including unused pins. AGND pin 15 returns the two driver bypass capacitors. HS pin 11 returns the bootstrap capacitor. The corresponding connections to the low-side source and SW are internal to the package. Pin 15 is modelled as passive for ERC. Keep these paths separate from the external power pours. See the pin tables and section 8.4 of [TI R026](https://www.ti.com/lit/ds/symlink/lmg2100r026.pdf#page=19) and [TI R044](https://www.ti.com/lit/ds/symlink/lmg2100r044.pdf#page=19).

**U and W sensing.** R110 and R210 now mirror each other at (±16.157, 16.157) mm on a 22.85 mm radius. U103/U203 and C111/C211 also mirror across the shaft. The U thermal reserve is restored. R210 retains its ADC channel B reference and moves to sheet W. Use the KiCad net column in Pins.csv. Original aliases record the previous mapping. See [firmware mapping](Features.md). Both sense connections reach pins 8 and 1. The narrow branches are electrically connected but unequal. The U output branch changes layers twice. Check pickup location on the two-terminal lands, loop area, common-mode transients and ADC settling. The 0.15 mm sense branches extend outside the high-current plane windows. The checker reports their projected overlap separately. Segment sums over L2 are 6.31 mm² on R026 and 7.14 mm² on R044. The wider power pours and bridge contact checks remain separate.

The shunt outputs have mirrored copper and five mirrored via positions each. The bridge ends differ to accommodate pin orientations and bypasses. All three paths use L1, L4 and L6. At 12 A RMS per phase the [copper model](Phase-loss.md) predicts about 21% less dissipation with L4 than with the same outer copper alone. The 3D preview omits zone geometry and some shunt markings. The R026 GLB exporter also reported a local wire self-intersection near U49. Use the PCB for exact pad and mask geometry. Use the filled KiCad boards and layer plots for copper review.

Run [check_power_stage.py](check_power_stage.py) with KiCad 10 Python after refilling. It checks the DC and phase paths, shunt separation, local returns and overlap of selected switching pads, traces and pours with the filled inner ground and supply planes. Keep signal return paths clear of the windows. Check narrow sections, via current sharing, voltage drop, switch overshoot, EMI and temperature on the actual stack. Continuity alone establishes no current rating.

## FPGA power routing

The original probe coordinates carry over to this routing pass. C1001–C1020 and R90, R91, R92 and R94 moved on the rear to open short through-via paths. C1009 is now outside the ball field toward the mounting hole. Verify bypass loop inductance and mounting access there. Some ground balls share local traces. The two inductor outputs have widened copper and paired through vias. No new via-in-pad or blind vias were used.

[check_fpga_power.py](check_fpga_power.py) uses the KiCad connectivity database on the filled PCB. It checks 10 CORE balls to L43.2, 13 V33 balls to L42.2, three AUX18 balls to U44.5 and 39 GND balls to TP11. It also checks both pads on C1001–C1022 against those same nodes. Run it with KiCad 10 Python alongside [check_probes.py](check_probes.py) after refilling or changing the layout.

These checks establish copper continuity. Recheck the narrow AUX18 path and the copper left between via clearances after signal routing. Regulator operation, current capacity, voltage drop, sequencing and transient response remain unverified. The boards must remain unpowered.

## JLCPCB cost and fabrication

Use six layers with conventional through vias for the first quote. Target [JLC06161H-3313](https://jlcpcb.com/impedance) at nominal 1.6 mm. The KiCad stack is still a placeholder with 35 µm inner copper. Replace it with the ordered dielectric and copper values including the thinner inner foil before calculating USB geometry or sizing power pours.

The new routes use 0.45/0.20 or 0.55/0.30 mm land/drill pairs and avoid new via-in-pad. Check [JLCPCB limits and surcharges](https://jlcpcb.com/capabilities/pcb-capabilities) at order time. Local exceptions include 0.125 mm U10 pad-to-via and pad-to-track, 0.15 mm other IC pad-to-track and 0.19 mm for J3 locating holes. New rules allow 0.15 mm clearance between 0.15 mm tracks and 0.175 mm from those tracks to vias. These reduced spacings need fabricator review. Review mask webs and drill registration. R044 already has 45 small plated holes in the bridge pads. Confirm how those footprint holes are classified and whether [filled and capped processing](https://jlcpcb.com/news/free-via-in-pad-6-20-layer-pcbs-pofv) covers them before assuming standard pricing.

Each [R026](026/Assembly-groups.csv) or [R044](044/Assembly-groups.csv) shortlist groups 187 proposed placements (87 front, 100 rear) into 68 value/package combinations. These are sourcing worksheets. Exact MPNs, LCSC IDs, stock, feeder count and pricing remain unverified.

1. Quote double-sided Standard PCBA first. [JLCPCB's assembly guide](https://jlcpcb.com/blog/reduce-pcb-assembly-cost-prototype) explains the two-sided requirement. A larger disc alone will not eliminate the second assembly pass. Moving all rear parts also conflicts with the central motor-facing sensor and short bypass paths.
2. Consolidate the 46 × 100 nF, 19 × 10 kΩ and 11 × 1 µF 0402 groups where voltage, effective capacitance under bias, tolerance and temperature allow. Check the [assembly fee schedule](https://jlcpcb.com/help/article/pcb-assembly-price) for feeder loading, inspection and through-hole charges. Standard assembly can charge for both Basic and Extended feeders.
3. Compare 5 and 10 units with J1 and J4 fitted versus hand-installed. Include X-ray inspection of hidden joints and check the bridge, FPGA and sense component availability before committing footprints. Price R026 first to establish a baseline. Obtain separate quotes for R044 and the previous compact outline before claiming savings.

## Test points

[Front and rear probe map](Test-points.pdf) · [Coordinate table](Test-points.csv)

Both boards have the same 14 exposed 1 mm pads. Seven face the removable cover and seven face the motor, so rear access requires the board off the motor. The map mirrors the rear view left to right. Coordinates on both faces use top-view board axes in mm from the shaft centre, positive right and down. Use the map for identification. The tiny pads have no printed reference labels.

| Pads | Function |
|---|---|
| TP1–TP6 | BUS after R1, GATE5, SYS5, V33, AUX18 and CORE |
| TP7–TP8 | Fault LED drive and bridge enable |
| TP9–TP10 | Divided bus voltage and bus current amplifier output |
| TP11–TP14 | Two local ground references per face, all common GND |

J7 already exposes JTAG, V33 and GND. No extra stubs were added to the switching nodes, USB pair or FPGA clock. The pads have no paste apertures, no purchased parts and no pick-and-place entries. They are PCB-only footprints, so the schematic still has 197 references. Placement.csv includes the 14 additional PCB features.

Run [check_probes.py](check_probes.py) with KiCad 10 Python after updating the board from the schematic or moving components. It checks the pad details, coordinates, local copper connection to each listed endpoint and ground-plane membership. Before release, check end-to-end routing, probe-body clearance and access on assembled hardware. Keep these engineering files unpowered pending validation.
