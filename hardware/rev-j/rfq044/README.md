# R044 prototype quote · 17 December 2026

Use a fresh JLCPCB quote. Upload Gerbers-only.zip, JLC-BOM.csv and JLC-CPL.csv together. Reject any R026 artwork or saved part associations. Match [R044 PWM assignments](../044/pwm.xdc). Six layers, 1.6 mm FR-4, nominal 1 oz outer and 0.5 oz inner for the loss model. Confirm actual stack, USB 90 Ω differential geometry, finish, solder mask and drill treatment with the assembler. This layout retains 0.20 mm drills, including vias at the bridges. Review via filling/capping, paste and X-ray coverage before ordering. This is a review package only.

## Purchase estimate in USD

| Boards | Components | Per board |
|---:|---:|---:|
| 2 | 256.13 | 128.06 |
| 5 | 566.96 | 113.39 |
| 10 | 1051.43 | 105.14 |

Original.csv accounts for all 74 priced lines ($275.2842) and unpriced J3 in the supplied two-board quote. Costs.csv preserves the quoted spend for retained lines including minimum buys and prices changed lines at JLC public tiers. Fitted value is about $117 per board at those rates before unused quantities. Batch-prices.csv reprices all lines at public tiers, so the two-board result differs by under one cent. Quantities use the greater of demand plus listed fixed loss, assembly minimum and, for two boards, any retained quoted quantity. Actual attrition, inventory, feeder and assembly fees require a new quote. Excludes fabrication, assembly, shipping and taxes. Public inventory is unreserved.

- The [R044](https://jlcpcb.com/partdetail/C22453052) needs its dedicated TI RAR footprint. The pasted price already includes six R044 devices. No bridge savings counted.
- The R044 design uses the [60 V LMR16006X](https://www.ti.com/lit/ds/symlink/lmr16006.pdf), DS110W and SRN4018TA-220M. This accounts for much of the reduction versus the 100 V R026 supply. **External surge and braking protection is required.** Demonstrate U40 VIN below 54 V including transients before pack operation. The onboard TVS alone cannot ensure this. Verify inductor saturation, 600 mA rail budget, startup and gate supply tolerance including ripple. R50 shares 54.9 kΩ with the supervisor divider and targets 4.965 V. See [Power](../Power.md). The 15 A continuous input target is unqualified.
- Ten [Murata 10 µF 100 V X7S](https://jlcpcb.com/partdetail/C576517) replace Samsung 1210s. Check height and verify at least 34 µF combined effective capacitance under 42 V bias, temperature and tolerance before accepting. Preserve all ten positions.
- U6 and U102/U202/U302 use TI DCU 0.50 mm pitch instead of DCT. Confirm [latch](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf) and [AND gate](https://www.ti.com/lit/ds/symlink/sn74lvc2g08.pdf) lands. Verify J3 quantity and shorter 0.60 mm shield stake solder retention.
- Keep INA241A2 DGK on all three channels. U5 needs R64/R65/R137 at 2.37/1.50/2.37 kΩ and 20 mV/A firmware calibration. Verify ±19.83 A nominal DC trip by injection. R132/R133/R134 use 54.9/54.9/1 kΩ for nominal 44.32 V.
- Retain XC7S25. The cheaper XC7S15 loses A5–A8, B13 and other used balls per AMD [S15](https://www.xilinx.com/content/dam/xilinx/support/packagefiles/s7packages/xc7s15csga225pkg.txt) and [S25](https://www.xilinx.com/content/dam/xilinx/support/packagefiles/s7packages/xc7s25csga225pkg.txt) pin tables. Same package alone is insufficient. Keep simultaneous ADC, fast current sensing, hardware shutdown and encoder. Reconsider these only alongside a new architecture and validation plan.

## Placement review

106 top and 101 bottom, 71 codes. [Top](Top.svg) and [bottom](Bottom.svg) show schematic pad locations viewed from each face, with simplified pad shapes and approximate circular outline. Compare the marked pin 1/A1 positions to JLC's actual placement preview. Check both the face and polarity. The maps are reference drawings, not factory simulations.

Angles.csv retains all 41 angled placements. For 18 angled bottom placements and the rest of the bottom face the exporter uses 180° minus CAD angle before package offsets, following the [KiCad JLC tools convention](https://github.com/Bouni/kicad-jlcpcb-tools/blob/main/fabrication.py). XY stays in the common Gerber frame. J1 and J4 use estimated housing centres. Check their through-hole alignment and confirm J3 plug direction. Keep all fractional degrees.

Offsets.csv records rotation candidates from a least-squares match of common numbered pad centres in KiCad and public EasyEDA packages by code over four quarter turns. RMS measures differences between corresponding pad centres, including different pad shapes and lengths. It is not a placement tolerance. EasyEDA and JLC machine zero may differ. Verify all offsets with the assembler, particularly U101/U201/U301 at 312/0/48°, U103/U203, U47, diodes, J3 and oscillator Y1 (no library match). Check RAR exposed pads against the [TI drawing](https://www.ti.com/lit/ds/symlink/lmg2100r044.pdf). No preview has been approved. Request marked assembly drawings and X-ray of all bridges and FPGA. Re-run export.py with KiCad 10 after edits and refresh the maps and pricing separately.
