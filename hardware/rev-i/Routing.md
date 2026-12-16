# Rev I placement and routing

[Layer plots](Routing.pdf) · [Lengths and via counts](Route-lengths.csv) · [Return projections](Return-screen.csv) · [Mechanical checks](geometry.txt)

| Metric | Rev F R026 → I | Rev F R044 → I |
|---|---:|---:|
| ADC clock, mm | 45.36 → 3.32 | 45.77 → 3.32 |
| ADC clock vias | 4 → 0 | 4 → 0 |
| USB data vias per line | 2 → 0 | 2 → 0 |
| OC_OK total branches, mm | 108.06 → 69.21 | 105.89 → 74.82 |
| Bus current total branches, mm | 51.60 → 54.29 | 46.93 → 45.69 |
| Encoder clock, mm | 40.11 → 31.96 | 37.84 → 29.29 |

The revised section frees 17.2 mm² of front and 61.1 mm² of rear component courtyard area on each variant. These are summed KiCad courtyard differences for the replaced ICs, dividers and removed parts, spread across multiple locations. The 55 mm outline and connector positions are unchanged. U51 sits on the rear near the phase channels. U53, the shared DC ladder and the phase V references sit on the front.

Compared with Rev H, OC_OK shrinks from 93.76 to 69.21 mm on R026 and 81.11 to 74.82 mm on R044. I_BUS grows from 44.74 to 54.29 mm and 39.19 to 45.69 mm respectively. Check noise injection and trip accuracy while all three legs switch. R026 IW has ten vias across its branches. Verify pickup and settling at the ADC and comparator inputs before release.

L2 and L5 each have one ground region and no routed traces. Phase windows and antipads remain. All five ADC digital nets and USB D± stay on L1. The projected clock and USB track areas fall entirely over L2 ground in both exports. This geometric test excludes return inductance and impedance. ADC B still has local antipad overlap. Review its return and the analogue sensor routes.

USB D+ and D− have 16.04 and 19.36 mm of total track including the reversible plug branches. The connector and ESD fanout have uneven coupling. Resolve electrical path skew and differential impedance using the ordered stack and actual pads before signing off. Check return vias around the ESD device. Review the R026 U5 bypass detour around TP10, threshold pickup on BUS_DIV and GATE_DIV, long current-sense branches, rail widths, shutdown propagation and ground bounce. The shorter OC_OK tree still needs load and timing analysis. Track sums exclude barrel lengths and fill paths.

## Test points

[Probe map](Test-points.pdf) · [Coordinates](Test-points.csv). TP3 moved to (−8.26, −5.68) mm. TP10 stays on the rear at (10.42, 1.30) mm and now uses the trip sheet's I_BUS net. All 14 connections have been checked in both layouts. The rear plot uses the front coordinate frame. Confirm physical probe access with the housing removed.

## 10S voltage clearance review

The project passes the KiCad rules described in [README](README.md). A separate [comparison screen](clearance_screen.py) tests 0.20 mm between selected bus, phase, bootstrap and switching nets and other nets on existing copper in a temporary copy. It reports [26 pairs on R026 and 21 on R044](Clearance.csv) below 0.20 mm, down to 0.150 mm. These include fixed package lands at the current amplifiers and routing near U40. Run `python3 clearance_screen.py` with KiCad 10 CLI on PATH. Coordinates are absolute KiCad millimetres at the first item.

The 0.20 mm comparison is a design preference. Qualify actual spacing against the peak voltages, environment, contamination, altitude, applicable product requirements and fabrication tolerances before release. Prioritise moving feedback and telemetry away from fast edges. Changing footprints requires a fresh land-pattern and assembly review.
