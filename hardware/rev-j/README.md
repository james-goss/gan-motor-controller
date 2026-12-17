# Rev J · Rear-mounted GaN drive

**[R044 current sourcing and JLC upload files](rfq044/README.md)** · Use only the matching R044 artwork, BOM, CPL and both [clock](044/clock.xdc) and PWM constraints. The R026 files below are a separate variant.

**[R026 prototype handoff](Pilot.md)** · [Quote package](rfq/R026-QUOTE-ONLY.zip) · [Supplier availability](rfq/Availability.csv) · [Supply exceptions](rfq/Supply-review.csv)

**[Current PWM assignments, USB study, surge limits and thermal qualification](Qualification.md)**

[Prototype quote package](rfq/README.md) · [R026 review ZIP](rfq/R026-QUOTE-ONLY.zip) · [Candidate sources](rfq/candidates.csv)

**Design review only.** Both KiCad projects have connected schematics and placement on a 55 mm, six-layer PCB. Both have a dedicated ground and four-layer phase routing revision. **[10S · 36 V nominal · 42 V full · 15 A continuous DC input target](Power.md)** requires external surge and regenerative protection, independent current limiting and thermal qualification. See the [copper views and signal measurements](Routing.pdf) and [routing review](Routing.md). Do not fabricate, order a production BOM or energise these files.

**[Full design review, return paths and current targets](Review.md)** · [Ground map](renders/returns.png)

**[Front and rear probe map](Test-points.pdf)** · [Test point coordinates](Test-points.csv) · [Probe checks](Routing.md#test-points)

[Download the offline viewer](Viewer.html) and open locally. Choose **Enclosure only** to hide the stator, rotor and mounting ring. Use **Side** to see the uniform 11.65 mm profile. Both bridge options work in the fitted, open and exploded views. Select JST PH, USB-C or XT30 for a close-up. The LED controls simulate states.

![Fitted Ø60 motor and controller](renders/closed.png)

| KiCad 10 project | Schematic | Board | Checks |
|---|---|---|---|
| [R026 · 2.6 mΩ](026/Rev-J-026.kicad_pro) | [Root](026/Rev-J-026.kicad_sch) · [14-page PDF](026/Schematic.pdf) | [Board](026/Rev-J-026.kicad_pcb) · [CSV](026/Placement.csv) | [ERC](026/ERC.json) · [DRC](026/DRC.json) |
| [R044 · 4.4 mΩ](044/Rev-J-044.kicad_pro) | [Root](044/Rev-J-044.kicad_sch) · [14-page PDF](044/Schematic.pdf) | [Board](044/Rev-J-044.kicad_pcb) · [CSV](044/Placement.csv) | [ERC](044/ERC.json) · [DRC](044/DRC.json) |

Open the project from its complete folder. The root sheet links to 13 circuits. Global labels carry connections between sheets. R026 has 236 placed references including test and mechanical features. R044 also has 236. The PWM assignments differ. They require separate PCBs. The [pin list](Pins.csv) records the KiCad netlist for each including unused balls. [Parts](Parts.csv) records values, population and footprint choices. These are design values with provisional packages.

[Electrical review](Features.md) · [Enclosure dimensions and cooling](Mechanics.md) · [PWM and bus study](Power.md) · [Calculator](Study.html) · [STEP assembly](enclosure/Rear-module.step)

## Changes from Rev I

[Rev I](../rev-i/) and Rev J have the same fitted references. U45 now uses 16 Mbit flash. The PWM pin assignments changed. Use the correct variant constraints. The shunts now sit in line with the motor pads. [Compare copper losses](Phase-loss.md) and [review every routed net](Routing-audit.csv). The crystal capacitors and several signal routes also changed. Use the new placement files.

![Rear copper before and after](renders/shunt-comparison.png)

## Changes inherited from Rev I relative to Rev H

Both variants use 214 assembly placements with the [100 V regulator study](Buck.md). The viewer and earlier layer plots predate the R044 regulator and clock changes. Use KiCad for placement. Two TLV9024 quad comparators replace five packages, one ladder sets the two DC limits and the separate V33 supervisor is gone. The [electrical review](Features.md) explains why the arm latch and dual gate/bus monitor remain and lists the new brownout risks. Preserve [Rev H](../rev-h/) as the supervised baseline.

## Inherited 10S changes from Rev G

The 10S variant changes the 5 V buck frequency, catch diode, transient suppressor, bus capacitor ratings and population, LED resistor, voltage monitor and overvoltage divider. See the R026 regulator and PWM changes above. The [input analysis](Power.md) covers required external protection and [DC path loss](DC-loss.csv). Use the new ×25 voltage scaling in telemetry.

## Inherited changes from Rev F

- Gate undervoltage, bus overvoltage and reverse-current faults clear the arm latch.
- Reassigned the ADC interface to R6–R10 on FPGA bank 14. See the [proposed constraints](adc-interface.xdc) and [pin migration](Features.md).
- Kept the digital ADC and USB data traces on L1 over L2. Moved the reference capacitors and the SYS5 probe. [Routing comparison](Routing.md).
- Preserved the 55 mm PCB, connector positions, U/W sensing and Ø60 mm housing. The local RevF library nickname is retained for compatibility.

## Checks and assumptions

KiCad 10.0.8 reported zero ERC violations, zero schematic parity issues and **zero DRC violations and zero open connections** after refill on both boards. The DC bus and phase power paths have copper continuity. L2 and L5 are dedicated grounds with local switching windows. L3 and L4 carry parallel phase copper, power distribution and signal routing. See the [phase current calculations](Phase-loss.md). The U and W sense traces are connected. Review switching pickup and the USB, clock and PWM paths in [Review.md](Review.md) and the [route measurements](Route-lengths.csv). The three Dwgs.User outlines reserve rear thermal contact areas pending electrical and thermal review.

The 0.20 mm default clearance has local exceptions of 0.15 mm between pads on the same part and between IC pads and tracks, 0.125 mm from U10 pads to tracks and vias, 0.15 mm between 0.15 mm tracks and 0.175 mm from these tracks to vias. R044 now uses 0.30 mm nominal drills for all 493 routed vias and all 45 bridge thermal holes. See the [copper and assembly review](rfq044/README.md). Fabricator approval, via filling/capping, mask, paste and annular ring review are outstanding. A back-side component rule reserves the encoder area for U30, C30 and C31. [Geometric checks](geometry.txt) independently include the through-hole reserves. R026 has 0.024 mm at J4/C42. The earlier minimum was 0.060 mm at J301 and R210, with similar margins at the opposite shunt and C4/D1. Check placement tolerances before release. The stock USB4105 footprint has about 0.194 mm between its locating holes and adjacent pads. A J3-only hole clearance rule permits 0.19 mm there, subject to fabricator approval. The general hole clearance is 0.20 mm on R044 and 0.25 mm on R026.

The ERC result checks the symbols as drawn. Source terminals are designated on the input connectors and outgoing sides of the shunt and converter inductors. U41 represents the common SYS5 source for ERC. U50 feeds the same rail through a second ideal diode. Generic passive pins, custom symbols and global labels cannot establish the accuracy of pin functions, start-up, I/O voltages or fail-safe operation.

Run from this folder with KiCad 10 installed. Refresh the geometry with KiCad's Python environment and run the second script with Shapely installed.

```sh
for v in 026 044; do
  kicad-cli sch erc --format json -o "$v/ERC.json" "$v/Rev-J-$v.kicad_sch"
  kicad-cli pcb drc --refill-zones --schematic-parity --format json -o "$v/DRC.json" "$v/Rev-J-$v.kicad_pcb"
  kicad-cli sch export pdf -o "$v/Schematic.pdf" "$v/Rev-J-$v.kicad_sch"
done
# Run the three connectivity checks with KiCad 10 Python and pcbnew.
python3 check_power_stage.py
python3 check_probes.py
python3 check_fpga_power.py
python3 route_metrics.py
python3 audit_routes.py
python3 drill_screen.py
python3 clearance_screen.py
python3 check_revision.py
python3 export_courtyards.py
python3 verify.py
python3 ports.py --solids  # NumPy and CadQuery, checks selected viewer vertices against STEP
```

The project-local libraries include [KiCad library assets](https://www.kicad.org/libraries/license/) and adapted footprints. The [XT30 model](https://jlcpcb.com/partdetail/AMASS-XT30PWM/C431092) and R044 package model follow Rev E. The larger bridge and LED bodies are approximations. The R026 viewer uses 1 mm high body proxies for the WSON-8 and two QFN-16 parts. See [model source](enclosure/component_models.py). KiCad's standard 3D libraries are needed for all stock models. The offline viewer embeds rendered geometry and the Three.js licence.
