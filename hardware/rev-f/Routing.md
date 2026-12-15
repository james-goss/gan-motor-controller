# Rev F routing review

**Recommendation — use the 60 mm motor if the mechanical envelope permits.** Keep the 55 mm assembly as the compact option. The [copper plots and FPGA map](Routing.pdf) show the actual 50 mm boards. Neither board is ready to order or power up.

## Schematic review

The remote pull heads available for inspection were #1–3, covering the plan, early mock-up and round board. The matching redraw was on `hw/rev-f-schematic-style` at 74e267a. The routing branch combines that redraw with fea081c, retaining the later USB4105 footprint and symbol mapping. The merged design has 13 subsheets plus the root. Restored the power symbol library association and excluded H1–H3, J7 and the three internal phase lands from the assembly BOM. These remain on the board.

Compared netlists by reference and pin membership on each variant against fea081c. All 197 references and 273 nets including isolated unused pins matched after accounting for 94 renamed nets. Values, packages and DNP selections matched. [Pins.csv](Pins.csv) includes old aliases and present KiCad names. This checks for redraw regressions only. The protection and component questions in [Features.md](Features.md) remain open.

## What fits

| Motor and cover | PCB | Ideal disc area per face | Status |
|---|---|---:|---|
| Ø55 mm | Ø50 mm | 1,963.5 mm² | Current CAD |
| Ø60 mm | Ø55 mm | 2,375.8 mm² | Estimate using the same 2.5 mm radial allowance |

The extra 412.3 mm² per face (+21%) is a ring at the perimeter. Board flats, mounting holes, connector access, bearing geometry and thermal contacts reduce usable space. The current tightest checked courtyard to hole reserve gap is only 0.066 mm at U40/J1. It is a placement margin, not electrical clearance. The nominal connector gaps are in [geometry.txt](geometry.txt).

Under U10 the 0.8 mm pitch gives 14 × 14 interstitial positions. A 0.45 mm via land clears the nearest 0.4 mm ball pad by about 0.141 mm. Testing each centre against rotated rear pad rectangles with a 0.425 mm exclusion radius now leaves 115 candidates on either board, up from 49 before the second routing pass. Within this grid 26 positions carry supply vias and 31 carry ground vias. The 58 remaining sites are geometric candidates only. Check the signal fanout against existing routes, vias, reference planes and clearances. See page 7 of the [updated layer plots](Routing.pdf).

Before freezing the bus geometry, get the motor drawing and confirm the bolt circle, rotor clearance and encoder gap. On the larger board move the service and regulator groups toward the perimeter, reposition the flash and straps, then spread the three bridge cells with their local bypass networks intact. Reposition the cooling contacts and ports with them. Preserve the centre encoder and clustered phase exits. Verify temperature rise with measured losses and the motor hot. Added area alone gives no reliable increase in continuous current.

## Copper in this pass

| KiCad 10.0.8 check | R026 | R044 |
|---|---:|---:|
| Initial open items | 499 | 499 |
| Before FPGA power routing | 372 | 362 |
| After FPGA power routing | 227 | 218 |
| Open items now | 182 | 181 |
| Other DRC / schematic parity / ERC violations | 0 / 0 / 0 | 0 / 0 / 0 |
| Track segments / through vias | 487 / 279 | 488 / 262 |

Open counts are KiCad ratsnest items. They do not measure percentage completion. See the individual JSON reports linked in the [project index](README.md).

- L1 and L6 carry local routes. L2 and L5 are filled GND planes. L3 distributes BUS and CORE separately. L4 has separate V33 and AUX18 pours. All four inner layers have windows under the phase switching copper.
- Shifted C101/C201/C301 by 0.245 mm and reoriented local passives. Each of the six AND-output to bridge-input links uses one via. Surface lengths excluding the barrel are 2.77–3.11 mm on R026 and 3.33–3.48 mm on R044.
- Connected local bootstrap loops and supply bypasses, some ADC filter, regulator, LED and CAN termination links, and ground returns. Thermal outlines on Dwgs.User reserve space only.
- Next route the U and V Kelvin pairs, then resolve FPGA signal escape and regulator input, bootstrap and feedback loops. Finish remaining supply branches, gate commands, trip, configuration, SPI, CAN and USB. Check impedance, timing, fault behaviour, ripple, temperature rise and full DRC before release.

## DC link and phase routing

Pages 1–3 of [Routing.pdf](Routing.pdf) show R026. Pages 4–6 show R044. Both use the same layer assignments. The DC bus benefits from broad overlapping supply and return paths. Excess switched copper adds capacitance to nearby planes and can inject noise at each edge, so each phase uses only a local polygon and a short route to its terminal.

| Path | Copper |
|---|---|
| DC input | J1 to R1 on VIN, with D1 across the input. Six 0.55/0.30 mm vias take the post-shunt BUS to the L3 trunk. U5 has separate sense routes near R1. Verify pickup error at the two-terminal shunt. |
| Bridge supplies | Front BUS and PGND polygons couple the local DC-link capacitors to each bridge. L2 and L5 provide the shared ground return. |
| U | U101 to four vias, rear R110 and J101. |
| V | U201 to eight vias on R026 or six on R044, rear R210 and J201. |
| W | U301 directly to J301 on the front. |

**Schematic change since the redraw.** Comparing exported netlists found exactly 15 pin assignments changed on each board. Each bridge now has two local returns, bringing the count to 279 nets including unused pins. AGND pin 15 returns the two driver bypass capacitors. HS pin 11 returns the bootstrap capacitor. The corresponding connections to the low-side source and SW are internal to the package. Pin 15 is modelled as passive for ERC. Keep these paths separate from the external power pours. See the pin tables and section 8.4 of [TI R026](https://www.ti.com/lit/ds/symlink/lmg2100r026.pdf#page=19) and [TI R044](https://www.ti.com/lit/ds/symlink/lmg2100r044.pdf#page=19).

**Placement tradeoff.** R110 moved toward the telemetry circuitry. R210 moved into the former R110 location to shorten the V current path. This reduces the [U cooling reserve](Mechanics.md) and leaves longer sense paths to U103 and U203. Pins 1 and 8 of both amplifiers still need paired Kelvin connections directly at the shunt pads. Review amplifier placement, coupling into the ADC and temperature sensor, and clearance at H2 before locking these routes.

Run [check_power_stage.py](check_power_stage.py) with KiCad 10 Python after refilling. It checks the DC and phase paths, shunt separation, local returns and overlap of selected switching pads, traces and pours with the four filled inner planes. Keep signal return paths clear of the windows. Check narrow sections, via current sharing, voltage drop, switch overshoot, EMI and temperature on the actual stack. Continuity alone establishes no current rating.

## FPGA power routing

The 50 mm outline, motor interface and probe coordinates are unchanged. C1001–C1020 and R90, R91, R92 and R94 moved on the rear to open short through-via paths. C1009 is now outside the ball field toward the mounting hole. Verify bypass loop inductance and mounting access there. Some ground balls share local traces. The two inductor outputs have widened copper and paired through vias. No new via-in-pad or blind vias were used.

[check_fpga_power.py](check_fpga_power.py) uses the KiCad connectivity database on the filled PCB. It checks 10 CORE balls to L43.2, 13 V33 balls to L42.2, three AUX18 balls to U44.5 and 39 GND balls to TP11. It also checks both pads on C1001–C1022 against those same nodes. Run it with KiCad 10 Python alongside [check_probes.py](check_probes.py) after refilling or changing the layout.

These checks establish copper continuity. Recheck the narrow AUX18 path and the copper left between via clearances after signal routing. Regulator operation, current capacity, voltage drop, sequencing and transient response remain unverified. The shared V33 net still has open connections away from the FPGA. The boards must remain unpowered.

## JLCPCB cost and fabrication

Use six layers with conventional through vias for the first quote. Target [JLC06161H-3313](https://jlcpcb.com/impedance) at nominal 1.6 mm. The KiCad stack is still a placeholder with 35 µm inner copper. Replace it with the ordered dielectric and copper values including the thinner inner foil before calculating USB geometry or sizing power pours.

The new routes use 0.45/0.20 or 0.55/0.30 mm land/drill pairs and avoid new via-in-pad. Check [JLCPCB limits and surcharges](https://jlcpcb.com/capabilities/pcb-capabilities) at order time. Local exceptions include 0.125 mm U10 pad-to-via, 0.15 mm IC pad-to-track and 0.19 mm for J3 locating holes. Review mask webs and drill registration. R044 already has 45 small plated holes in the bridge pads. Confirm how those footprint holes are classified and whether [filled and capped processing](https://jlcpcb.com/news/free-via-in-pad-6-20-layer-pcbs-pofv) covers them before assuming standard pricing.

Each [R026](026/Assembly-groups.csv) or [R044](044/Assembly-groups.csv) shortlist groups 187 proposed placements (81 front, 106 rear) into 68 value/package combinations. These are sourcing worksheets. Exact MPNs, LCSC IDs, stock, feeder count and pricing remain unverified.

1. Quote double-sided Standard PCBA first. [JLCPCB's assembly guide](https://jlcpcb.com/blog/reduce-pcb-assembly-cost-prototype) explains the two-sided requirement. A larger disc alone will not eliminate the second assembly pass. Moving all rear parts also conflicts with the central motor-facing sensor and short bypass paths.
2. Consolidate the 46 × 100 nF, 19 × 10 kΩ and 11 × 1 µF 0402 groups where voltage, effective capacitance under bias, tolerance and temperature allow. Check the [assembly fee schedule](https://jlcpcb.com/help/article/pcb-assembly-price) for feeder loading, inspection and through-hole charges. Standard assembly can charge for both Basic and Extended feeders.
3. Compare 5 and 10 units with J1 and J4 fitted versus hand-installed. Include X-ray inspection of hidden joints and check the bridge, FPGA and sense component availability before committing footprints. Price R026 first to establish a baseline. Obtain separate quotes for R044 and the larger outline before claiming savings.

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

Run [check_probes.py](check_probes.py) with KiCad 10 Python after updating the board from the schematic or moving components. It checks the pad details, coordinates, local copper connection to each listed endpoint and ground-plane membership. A local connection may be part of an unfinished net. Before release, check end-to-end routing, probe-body clearance and access on assembled hardware. The current design is incomplete and must remain unpowered.
