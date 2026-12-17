# Rev J R026 prototype quote and DFM review

**Hold fabrication, stencil cutting, procurement and assembly.** This is an engineering review package. Please return pricing, lead times, sourcing exceptions and a marked-up assembly preview. No substitutions or panel changes are approved. Quote 5 and 10 units separately for comparison, with tooling, parts attrition and manual assembly itemised.

## What to quote

- One nominal 55 mm round design with connector reliefs. Retain the routed Edge.Cuts profile. Six-layer 1.6 mm FR-4, ENIG, double-sided assembly. Please propose a panel, rails, fiducials and breakaway locations clear of connector faces, edge pads and housing interfaces.
- Price 1 oz outer and 0.5 oz inner copper as the baseline and 1 oz inner as an option. The KiCad job metadata models 35 µm on all layers. The loss calculation assumes 35/17.5 µm and 20 µm via plating. Confirm actual stack, finished thickness, minimum barrel plating, hole tolerances and impedance geometry before stack approval. L2 and L5 are ground. Return the proposed 90 Ω differential USB geometry with a coupon option. Review the nominal 0.18 mm pair width and 0.21 mm gap on L1 over L2 with actual solder mask.
- Quote supplied J1 XT30PW-M and J4 JST PH with separate insertion and solder labour. Also price omitting both from assembly for local fitting. Retain J3 USB-C shield tabs. Check full mating and connector overhang before panelisation.
- The Gerbers directory contains 13 artwork layers, two Excellon files and the KiCad job file. Keep the absolute plot origin. Separate plated and non-plated files include 0.20 mm plated drills and USB locating holes. The stencil plots are preliminary.

## Placement review

214 proposed placements per board, 109 top and 105 bottom. Quote-BOM.csv has 79 lines with precision splits and separate CAD functions. Keep the 0.1% resistors distinct. Excluded.csv lists 22 nonplacements, including JP1 CAN termination DNP, the three motor wire lands, three mounting holes, J7 and 14 probe pads. Confirm paste handling for JP1.

Quote-CPL.csv contains KiCad footprint anchors in mm, with the shaft at (100, −100), positive Y upwards and positive rotation counterclockwise in the top view. Do not mirror back-side X a second time. **These are review coordinates.** Reconcile pickup centres, pin 1 and library rotation on both faces. In particular J4 is anchored at pad 1 and J1 uses a custom origin. Inspect J3, all three rotated GaN devices, U10, U45, U46, diodes and bottom ICs individually. J1 pin 1 is intended positive and pin 2 negative. J4 pins 1–3 are CAN H, CAN L and GND.

## Sourcing and holds

All 214 placements have catalog codes. The import BOM combines identical MPN, footprint and code combinations into 76 lines. See Sourcing.md and Supply-review.csv before quoting. Match.csv is the empty uncoded-line check. Return any stock, MOQ, land or pinout exceptions. Use Littelfuse for D1. Verify 50 V resistor limits at R10/R69, C44 effective capacitance and Y2 startup with two 22 pF capacitors. JLC-BOM.csv is the four-column import version. Use Quote-CPL.csv for placement review. Gerbers-only.zip is for upload to a price calculator. Do not upload the entire review archive as artwork. A catalog match does not establish inventory, approved supplier, footprint compatibility or a price. Return the exact manufacturer, suffix, catalog code, stock, minimum purchase, lead time and alternatives for every line before purchase.

1. Confirm supply of U10 XC7S25-1CSGA225I, U101/U201/U301 LMG2100R026VBNR and U20 ADS7853IPWR first. For U5 and U103/U203 use the DGK package and specified gain. Reject DDF substitutions.
2. U45 uses [16 Mbit W25Q16JVUXIQ](https://jlcpcb.com/partdetail/WinbondElec-W25Q16JVUXIQ/C2843335) in the 3 × 2 mm USON footprint for one image. Reject 4 × 4 mm XGIQ substitutions. [AMD UG470 table 1-1](https://docs.amd.com/api/khub/documents/FOs3lXmlcWxBhTIFxVKyGA/content#page=10) gives 9,934,432 bits for one 7S25 image. Two full images exceed 16 Mbit. Confirm programmer support, boot mode, exposed pad and final image map.
3. Return manufacturer bias and temperature curves for all ten 10 µF 100 V capacitors, plus ripple rating and height. Verify 0402 and 0603 high-voltage values. L40 is Würth 74438356220 on WE-MAPI 4020 lands. Reject SRN4018 substitutions. Confirm 0.024 mm J4/C42 courtyard margin and solder access. Check inductors for saturation, heating and height, shunts for pulse and hot continuous dissipation, LEDs for orientation and oscillators for load and pinout.
4. Inspect the custom [TI VBN package](https://www.ti.com/lit/ds/symlink/lmg2100r026.pdf), especially stencil segmentation, solder mask and voiding. Request X-ray coverage of U10 and all GaN joints. Confirm capability at 0.125 mm FPGA clearance, roughly 0.194 mm USB peg-to-pad clearance, 0.060 mm nominal shunt-to-terminal courtyard margin and the smallest annular rings. Check the actual cable and soldering tool clearance.
5. Electrical release remains with the designer. LM5017 load and transient margin, braking energy, supply sequencing, shutdown timing, USB impedance and current limiting remain open. No powered test is requested. The 15 A continuous DC target is unqualified.

## Regeneration in the repository

Run `KICAD_CLI=/path/to/kicad-cli python3 rfq/export.py` from hardware/rev-j with KiCad 10. The script reruns ERC, DRC and parity, verifies fitted references, footprint package, side, rotation and coordinates against the design exports and packages the artwork and quote tables. Use [JLCPCB BOM](https://jlcpcb.com/help/article/bill-of-materials-for-pcb-assembly), [placement](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly) and [fabrication capabilities](https://jlcpcb.com/capabilities/pcb-capabilities/) for final supplier review.
