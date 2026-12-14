# Rev E • recessed DC input and rear motor housing

**Placement and engineering study. Do not fabricate or energise these files.** Both KiCad boards are standalone, six-layer mechanical studies without an integrated schematic, net assignments, traces or a qualified thermal design. Existing project files and Rev C remain as references.

![Rev E with the rear cover removed](renders/open.png)

**[Download the offline 3D viewer](Viewer.html)** · [Interactive PWM study](Study.html) · [Feature comparison and gaps](Features.md) · [Loss and filter analysis](Power.md) · [Thermal and enclosure notes](Mechanics.md)

Save the HTML files locally and open in a WebGL-capable browser. In the viewer, switch between R044 and R026, pick a part, try run/fault/off and inspect the PCB, open, fitted or exploded assembly. The 3D viewer bundles both KiCad GLBs, housing meshes and the Three.js runtime. If WebGL is unavailable the static KiCad images show the boards. Render colours are illustrative. The connector is highlighted in gold in the viewer.

| Version | KiCad board | Renders |
|---|---|---|
| R026 · 2.7/2.6 mΩ high/low | [VBN, 18 pads](026/Rev-E-026.kicad_pcb) | [Top](renders/Rev-E-026-top.png) · [Back](renders/Rev-E-026-bottom.png) · [Oblique](renders/Rev-E-026-perspective.png) |
| R044 · 4.4/4.3 mΩ high/low | [RAR, 17 pads](044/Rev-E-044.kicad_pcb) | [Top](renders/Rev-E-044-top.png) · [Back](renders/Rev-E-044-bottom.png) · [Oblique](renders/Rev-E-044-perspective.png) |
| Rear module | [Housing and motor envelope STEP](enclosure/Rear-module.step) | [Open](renders/open.png) · [Fitted](renders/closed.png) · [Exploded](renders/split.png) |
| Strictly circular alternative | [Low-profile contacts and matching housing](round-option/README.md) | [Top](round-option/Rev-E-026-top.png) |

## Proposed starting point

- Preserve the 50 mm envelope. The one-piece XT30PW-M sits inside a finger recess. The mating face sits at X24.4 and the small PCB flat at X24.05. No projecting PCB extension. A 5 mm connector needs a local lid pocket. The original height target remains achievable with the separate 2.5 mm contact alternative.
- Keep the U/V/W leads together at 30° pitch. Place the bridges 48° apart. Measure U and V, reconstruct W, keep the independent bus shunt. Each package gets its own insulated top and bottom cooling provision. The V phase lies between the other two, so measure thermal coupling under load.
- Start the comparison with R026, 150 kHz, 24 V nominal, 10 A RMS phase target and an illustrative 25 µH motor. Keep the 20 A peak goal separate. Estimated loss at 100 °C across the bridges drops from 2.33 to 1.60 W. At maximum modulation the XT30 and DC current limit can constrain the drive before the larger FETs do.
- Retain eight nominal 10 µF bus capacitors and space for two additional parts. Confirm DC bias and cable damping before choosing final count or any input filter. The low-profile DC option, bridge variant, motor interface and proposed protection additions remain design choices.

## Verification and reproducibility

Open each board in KiCad 10 with the standard 3D libraries installed. Keep each local fp-lib-table, model and footprint directory beside its board. Each primary variant has 125 footprints, including 118 modelled components. The test pads, holes and JTAG lands require no body. Each folder includes a placement CSV, a geometric snapshot, zone coordinates and a raw DRC report.

- [Geometry report](geometry.txt) covers both faces, cross-board holes, the encoder reserve, nominal upper and lower boss footprints and DC anchor pads. Zero unintended courtyard intersections. Minimum component courtyard distance is 0.107 mm at C1/H1. The tightest opposite-face mechanical reserve is about 0.083 mm between a USB hole reserve and Y2. These are nominal geometry checks, with no tolerance or routed copper guarantee.
- [026 DRC](026/DRC.json) reports **81 errors, 3 warnings**. [044 DRC](044/DRC.json) reports **126 errors, 3 warnings**. Both have 70 gaps of 0.15 mm under a 0.20 mm rule, four coincident USB pad pairs plus four mask reports, three intentional encoder keepout hits at U30/C30/C31 and three isolated copper warnings. R044 adds 45 holes of 0.20 mm under a 0.30 mm rule. Confirm fab rules, mating USB nets, mask, copper and via technology before release. A netless board cannot establish electrical continuity.
- The repository check script only discovers matching .kicad_pro roots. The legacy power-board ERC found 0 errors and 293 library-link warnings in this environment. Those warnings fail the script. Rev E was checked separately with KiCad 10.0.8. No checks were disabled.
- Run the following from this directory. The KiCad export uses its own Python with pcbnew. The numerical scripts use normal Python 3 with NumPy and Shapely. The CAD scripts use CadQuery 2.8. The PCB files are the placement source of truth. After edits, update Placement.csv and zones.json to match, re-export the geometry, run independent DRC and regenerate affected renders. The HTML is a self-contained snapshot.

```sh
python3 sweep.py
python3 verify.py
python3 enclosure/housing.py
kicad-cli pcb drc --format json -o 026/DRC.json 026/Rev-E-026.kicad_pcb
kicad-cli pcb drc --format json -o 044/DRC.json 044/Rev-E-044.kicad_pcb
# Run export_courtyards.py with KiCad Python before verify.py if the board changes.
```

## Model provenance and outstanding checks

The R044 library and package model descend from the repository power-board work. The R026 study lands approximate [TI drawing VBN0018A](https://www.ti.com/lit/ds/symlink/lmg2100r026.pdf#page=24) with rectangular pad segments. Verify mask-defined lands, stencil segmentation, split PGND pads, NC pins and thermal vias directly against the latest drawing. The variants are **different PCBs**. Never treat the two modules as interchangeable on one footprint.

The [ACH](https://jlcpcb.com/partdetail/JST-BM03B_ACHSS_GANETF/C5118705) and [XT30PW-M](https://jlcpcb.com/partdetail/AMASS-XT30PWM/C431092) models are from the respective EasyEDA listings. The XT30 layout uses the AMASS pin centres with provisional drill allowances. The larger bridge and coloured LED bodies are dimensional approximations from [the component model script](enclosure/component_models.py). U10, J3, Y1, L42/L43 and U48 have substitute bodies. Generic regulator values still need actual part choices. The [KiCad libraries](https://www.kicad.org/libraries/license/) supply standard footprints and body models. The viewer includes the Three.js MIT notice.

No complete tolerance analysis, mechanical FEA, thermal FEA, routed EMI/current verification, connector endurance test or bench measurement has been performed. Use the [feature review](Features.md) as the checklist for developing the integrated schematic.
