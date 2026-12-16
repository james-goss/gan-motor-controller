# Rev H placement and routing

[Layer plots](Routing.pdf) · [Lengths and via counts](Route-lengths.csv) · [Return projections](Return-screen.csv) · [Mechanical checks](geometry.txt)

| Metric | Rev F R026 → H | Rev F R044 → H |
|---|---:|---:|
| ADC clock, mm | 45.36 → 3.32 | 45.77 → 3.32 |
| ADC clock vias | 4 → 0 | 4 → 0 |
| USB data vias per line | 2 → 0 | 2 → 0 |
| OC_OK total branches, mm | 108.06 → 93.76 | 105.89 → 81.11 |
| Bus current total branches, mm | 51.60 → 44.74 | 46.93 → 39.19 |
| Encoder clock, mm | 40.11 → 31.96 | 37.84 → 29.29 |

Moved U4 and its threshold network to the control side. U54 sits behind the telemetry section near the latch. U55 sits beside the indicators. U56 sits beside the phase comparator circuitry. ADC reference capacitors now sit symmetrically next to the reference pins, with a pad-centre span of about 2.36 mm each, down from 5.24 and 6.31 mm. C74 and C75 flank the ADC digital pin row. C41 to L40 courtyard gap grew from 0.05 to 0.21 mm.

L2 and L5 each have one ground region and no routed traces. Phase windows and antipads remain. All five ADC digital nets and USB D± stay on L1. The projected clock and USB track areas fall entirely over L2 ground in both exports. This geometric test excludes return inductance and impedance. ADC B still has local antipad overlap. Review its return and the analogue sensor routes.

USB D+ and D− have 16.04 and 19.36 mm of total track including the reversible plug branches. The connector and ESD fanout have uneven coupling. Resolve electrical path skew and differential impedance using the ordered stack and actual pads before signing off. Check return vias around the ESD device. Review the R026 U5 bypass detour around TP10, threshold pickup on BUS_DIV and GATE_DIV, long current-sense branches, rail widths, shutdown propagation and ground bounce. The shorter OC_OK tree still needs load and timing analysis. Track sums exclude barrel lengths and fill paths.

## Test points

[Probe map](Test-points.pdf) · [Coordinates](Test-points.csv). TP3 moved to (−8.26, −5.68) mm. TP10 stays on the rear at (10.42, 1.30) mm and now uses the trip sheet's I_BUS net. All 14 connections have been checked in both layouts. The rear plot uses the front coordinate frame. Confirm physical probe access with the housing removed.

## 10S voltage clearance review

The project passes the KiCad rules described in [README](README.md). A separate [comparison screen](clearance_screen.py) tests 0.20 mm between selected bus, phase, bootstrap and switching nets and other nets on existing copper in a temporary copy. It reports [25 pairs on R026 and 24 on R044](Clearance.csv) below 0.20 mm, down to 0.150 mm. These include fixed package lands at the current amplifiers and routing near U40. Run `python3 clearance_screen.py` with KiCad 10 CLI on PATH. Coordinates are absolute KiCad millimetres at the first item.

The 0.20 mm comparison is a design preference. Qualify actual spacing against the peak voltages, environment, contamination, altitude, applicable product requirements and fabrication tolerances before release. Prioritise moving feedback and telemetry away from fast edges. Changing footprints requires a fresh land-pattern and assembly review.
