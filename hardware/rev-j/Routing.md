# Rev J placement and routing

**R044 update.** Use the [new export and build notes](rfq044/README.md). Earlier layer plots and comparisons below predate the larger holes, ENABLE detour and parallel input copper. Route-lengths.csv uses the updated artwork.

**[Current PWM assignments, USB study, surge limits and thermal qualification](Qualification.md)**

[Layer plots](Routing.pdf) · [Lengths and via counts](Route-lengths.csv) · [Return projections](Return-screen.csv) · [Mechanical checks](geometry.txt)

## Mirrored phase routing

![R026 rear copper](renders/shunt-comparison.png)

R110 and R210 moved from a 22.85 mm radius to (±14.70, 15.35) mm about the shaft, with R110 on the left. Their rear pad axes now point toward the terminals. The output fills and eight 0.30 mm power holes per output are mirrored. The two bridge pin 5 exits have different orientations relative to their terminals. Forcing identical input copper would add a bend. The incoming U and W pours use 10 and 12 vias respectively on R026 and 10 and 13 on R044. V stays direct.

The [four-layer solve](Phase-loss.md) captures the shorter output run. The W bridge-to-shunt section alone got worse on both versions. Check the concentrated R044 W barrel current and validate the shunt taps with a differential probe. The sense branches share copper with the land. Their effective Kelvin points depend on current distribution. R026 now crosses layers twice on each PH sense branch, adding two small W vias. R044 needs no PH crossovers. Inspect the roughly 0.060 mm courtyard margins by the lugs with actual solder fillets and cable tooling.

## Historical second routing pass before the PWM changes

Compared with [the first Rev J layout](https://github.com/james-goss/gan-motor-controller/commit/0f3fcc34ae8262506ae0f5f9fd7ebcbba573d03a), this pass kept the connectors, shunts, ICs and netlist fixed. Lengths below sum all planar branches.

| Net | Before → after, mm | Vias |
|---|---:|---:|
| R026 ENABLE | 78.46 → 62.05 | 8 |
| R026 PWM.U_H | 19.21 → 18.22 | 4 → 3 |
| R026 PWM.U_L | 20.81 → 19.14 | 3 |
| R026 PWM.V_L | 21.04 → 19.95 | 3 |
| R044 PWM.V_L | 35.12 → 31.51 | 3 |
| R044 BUS_DIV | 19.65 → 17.27 | 2 |
| R044 ARM | 31.35 → 30.98 | 3 → 2 |
| R044 JTAG.TMS | 38.63 → 34.97 | 3 |

On R026 the outer ENABLE copper projected outside ground increases slightly from 1.018 to 1.041 mm². PWM.U_H drops from 0.453 to 0.297 mm². On R044 BUS_DIV drops from 0.298 to 0.149 mm². None of the changed signals crosses a phase window on an outer layer. Kept the earlier R026 encoder clock and R044 IU because shorter trials increased off-plane area. Confirm transitions and shutdown timing on hardware.

## Whole-board comparison with Rev I

The [audit](Routing-audit.csv) covers 124 R026 and 117 R044 net entries. Run [audit_routes.py](audit_routes.py) with KiCad Python alongside Rev I. For each unfilled net, compare summed planar track length with a minimum spanning tree of pad centres. Flag a detour above 1.6× and more than 3 mm excess. Flag four or more vias separately. A branched tree, package escape, clearance or return path can justify extra length. Filled nets require separate copper analysis.

| Screen | R026 | R044 |
|---|---:|---:|
| Filled nets | 11 | 11 |
| Detour | 16 | 18 |
| Four or more vias on unfilled nets | 18 | 13 |
| Both flags | 6 | 3 |

Swapping C86 and C87 shortened XI from 4.56 to 3.04 mm and XO from 14.28 to 10.55 mm on both. XO still has a detour and each leg retains one via. Verify load capacitance and startup. R026 shortens CAN_TX, TDI, ARMED and BUS_DIV. R044 shortens REF3, ENC.CS, SCL and PROGRAM. ENC.CS drops from four vias to two and REF3 from five to four.

1. Prioritise switching and shutdown paths. R026 ENABLE spans 62.05 mm across branches with eight vias. PWM.V_H spans 25.38 mm with four. R044 PWM.W_L spans 13.84 mm with one and OC_OK spans 74.82 mm with five. Check edge timing, common-mode pickup and nearby ground transitions. Short outer escapes can overlap antipads even with continuous planes.
2. Review analogue thresholds and references, especially LO on R026 and AVG on R044. Check U43 feedback against the switching loop. Place or reassign pins before forcing shorter paths through noisy regions.
3. Next consider R026 encoder clock and data, R044 FLASH_CS and both JTAG trees. R026 TDI still totals 61.96 mm. Check actual clock rates and edge speeds. Length alone cannot establish signal integrity.

## Historical comparison

| Metric | Rev F R026 → J | Rev F R044 → J |
|---|---:|---:|
| ADC clock, mm | 45.36 → 3.32 | 45.77 → 3.32 |
| ADC clock vias | 4 → 0 | 4 → 0 |
| USB data vias per line | 2 → 0 | 2 → 0 |
| OC_OK total branches, mm | 108.06 → 69.21 | 105.89 → 74.82 |
| Bus current total branches, mm | 51.60 → 54.29 | 46.93 → 45.69 |
| Encoder clock, mm | 40.11 → 31.96 | 37.84 → 29.29 |

The Rev I trip simplification freed 17.2 mm² of front and 61.1 mm² of rear component courtyard area on each variant. These are summed KiCad courtyard differences for the replaced ICs, dividers and removed parts, spread across multiple locations. The 55 mm outline and connector positions are unchanged. U51 sits on the rear near the phase channels. U53, the shared DC ladder and the phase V references sit on the front.

Compared with Rev H, OC_OK shrinks from 93.76 to 69.21 mm on R026 and 81.11 to 74.82 mm on R044. I_BUS grows from 44.74 to 54.29 mm and 39.19 to 45.69 mm respectively. Check noise injection and trip accuracy while all three legs switch. R026 IW has ten vias across its branches. Verify pickup and settling at the ADC and comparator inputs before release.

L2 and L5 each have one ground region and no routed traces. Phase windows and antipads remain. All five ADC digital nets and USB D± stay on L1. The projected clock and USB track areas fall entirely over L2 ground in both exports. This geometric test excludes return inductance and impedance. ADC B still has local antipad overlap. Review its return and the analogue sensor routes.

USB D+ and D− have 17.01 and 19.24 mm of total track including the reversible plug branches. The connector and ESD fanout have uneven coupling. Resolve electrical path skew and differential impedance using the ordered stack and actual pads before signing off. Check return vias around the ESD device. Review the R026 U5 bypass detour around TP10, threshold pickup on BUS_DIV and GATE_DIV, long current-sense branches, rail widths, shutdown propagation and ground bounce. The shorter OC_OK tree still needs load and timing analysis. Track sums exclude barrel lengths and fill paths.

## Drill review

A [drill-to-land geometry screen](Drill-screen.csv) on the filled boards found approximately 0.25 mm minimum from the nearest nominal drill edge to the shunt pads after moving the output vias. Moving the BUS via at C2 and redistributing the R044 W cluster cleared all three previous overlaps. Nominal drill edges now clear C2 pad 1 by 0.260 mm on both boards and U301 pad 5 by 0.218 mm on R044. This checks via drills against SMD lands only. Confirm drill registration, annular rings, paste, mask and package holes with the assembler.

## Test points

[Probe map](Test-points.pdf) · [Coordinates](Test-points.csv). TP3 moved to (−8.26, −5.68) mm. TP10 stays on the rear at (10.42, 1.30) mm and now uses the trip sheet's I_BUS net. All 14 connections have been checked in both layouts. The rear plot uses the front coordinate frame. Confirm physical probe access with the housing removed.

## 10S voltage clearance review

The project passes the KiCad rules described in [README](README.md). A separate [comparison screen](clearance_screen.py) tests 0.20 mm between selected bus, phase, bootstrap and switching nets and other nets on existing copper in a temporary copy. It reports [six pairs per board](Clearance.csv) below 0.20 mm, down to 0.150 mm. All six are within U5, U103 and U203, between pins 1 and 2 and pins 7 and 8. The routing changes and a 0.113 mm shift of C303 removed the other flags, including those near U40. Run `python3 clearance_screen.py` with KiCad 10 CLI on PATH. Coordinates are absolute KiCad millimetres at the first item.

The 0.20 mm comparison is a design preference. Qualify actual spacing against the peak voltages, environment, contamination, altitude, applicable product requirements and fabrication tolerances before release. Prioritise moving feedback and telemetry away from fast edges. Changing footprints requires a fresh land-pattern and assembly review.
