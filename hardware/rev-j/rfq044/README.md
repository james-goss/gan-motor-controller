# R044 prototype quote · 18 December 2026

Use a fresh JLCPCB quote. Upload Gerbers-only.zip, JLC-BOM.csv and JLC-CPL.csv together. Reject any R026 artwork or saved part associations. Match [R044 PWM assignments](../044/pwm.xdc) and [clock constraint](../044/clock.xdc). Six layers, 1.6 mm FR-4, 1 oz nominal on all six layers. Confirm actual stack, USB 90 Ω differential geometry, finish, solder mask and drill treatment with the assembler. Minimum plated drill 0.30 mm and minimum ordinary via diameter 0.45 mm. Require filled and copper-capped vias under the bridges. Review via filling/capping, paste and X-ray coverage before ordering. This is a review package only.

## Purchase estimate in USD

| Boards | Components | Per board |
|---:|---:|---:|
| 2 | 265.42 | 132.71 |
| 5 | 593.36 | 118.67 |
| 10 | 1098.32 | 109.83 |

Original.csv accounts for all 74 priced lines ($275.2842) and unpriced J3 in the supplied two-board quote. Costs.csv and Batch-prices.csv apply JLC public tiers across all 74 codes. Costs.csv marks matching quote lines. Quantities use the greater of demand plus listed fixed loss, assembly minimum and, for two boards, any retained quoted quantity. Actual attrition, inventory, feeder and assembly fees require a new quote. Excludes fabrication, assembly, shipping and taxes. Public inventory is unreserved.

- The [R044](https://jlcpcb.com/partdetail/C22453052) needs its dedicated TI RAR footprint. The pasted price already includes six R044 devices. No bridge savings counted.
- U40 is now [LM5017SD/NOPB](https://www.ti.com/product/LM5017), 100 V and 600 mA. D5 is removed. Validate [rail loading](../Buck.md), hot plug and braking with external protection. Keep the 54 V system ceiling.
- Ten [Murata 10 µF 100 V X7S](https://jlcpcb.com/partdetail/C576517) replace Samsung 1210s. Check height and verify at least 34 µF combined effective capacitance under 42 V bias, temperature and tolerance before accepting. Preserve all ten positions.
- U6 uses TI DCU and U102/U202/U302 use Nexperia VSSOP at 0.50 mm pitch. Confirm [latch](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf) and [AND gate](https://assets.nexperia.com/documents/data-sheet/74LVC2G08_Q100.pdf) lands. Verify J3 quantity and shorter 0.60 mm shield stake solder retention.
- Keep INA241A2 DGK on all three channels. U5 needs R64/R65/R137 at 2.37/1.50/2.37 kΩ and 20 mV/A firmware calibration. Verify ±19.83 A nominal DC trip by injection. R132/R133/R134 use 54.9/54.9/1 kΩ for nominal 44.32 V.
- Retain XC7S25. The cheaper XC7S15 loses A5–A8 and other used balls per AMD [S15](https://www.xilinx.com/content/dam/xilinx/support/packagefiles/s7packages/xc7s15csga225pkg.txt) and [S25](https://www.xilinx.com/content/dam/xilinx/support/packagefiles/s7packages/xc7s25csga225pkg.txt) pin tables. Same package alone is insufficient. Keep simultaneous ADC, fast current sensing, hardware shutdown and encoder. Reconsider these only alongside a new architecture and validation plan.

## Placement review

109 top and 105 bottom, 74 codes. [Top](Top.svg) and [bottom](Bottom.svg) show schematic pad locations viewed from each face, with simplified pad shapes and approximate circular outline. Compare the marked pin 1/A1 positions to JLC's actual placement preview. Check both the face and polarity. The maps are reference drawings, not factory simulations.

Angles.csv retains all 41 angled placements. For 18 angled bottom placements and the rest of the bottom face the exporter uses 180° minus CAD angle before package offsets, following the [KiCad JLC tools convention](https://github.com/Bouni/kicad-jlcpcb-tools/blob/main/fabrication.py). XY stays in the common Gerber frame. J1 and J4 use estimated housing centres. Check their through-hole alignment and confirm J3 plug direction. Keep all fractional degrees.

Offsets.csv records rotation candidates from a least-squares match of common numbered pad centres in KiCad and public EasyEDA packages by code over four quarter turns. RMS measures differences between corresponding pad centres, including different pad shapes and lengths. It is not a placement tolerance. EasyEDA and JLC machine zero may differ. Verify all offsets with the assembler, particularly U101/U201/U301 at 312/0/48°, U103/U203, U47, diodes, J3 and oscillator Y1 (no library match). Check RAR exposed pads against the [TI drawing](https://www.ti.com/lit/ds/symlink/lmg2100r044.pdf). No preview has been approved. Request marked assembly drawings and X-ray of all bridges and FPGA. Re-run export.py with KiCad 10 after edits and refresh the maps and pricing separately.

## R044 cost options

Use [Options.csv](Options.csv) for the full comparison. Run options.py after export.py. [J7-BOM.csv](J7-BOM.csv) and [J7-CPL.csv](J7-CPL.csv) are an optional matched pair for 197 placements and 67 codes. Use the same board and request paste suppression for the 17 omitted positions listed in options.py. J7 requires an external 3.3 V JTAG probe and a powered board. This omits USB power, USB serial and onboard programming. Verify idle JTAG levels, UART input bias and startup without U46. The USB opening will be empty. Shared line purchases retain the full assembly quantities as an allowance.

The mixed option buys three [INA241A2IDGKR](https://www.ti.com/product/INA241A/part-details/INA241A2IDGKR) per board and one spare per batch at TI's indicative $3.495. JLC must accept the [consignment](https://jlcpcb.com/help/article/consignment-part-terms-conditions) and its required spare quantity. Select the consigned stock for C36752877 only after approval. Keep JLC supply if extra costs exceed the last column in Options.csv. No orders placed.

Nexperia C548572 preserves gate functions and pin order. Check propagation, skew, shutdown margin and logic levels on hardware. C40 now uses ±10% Murata C2981733 at the same nominal rating. Check effective capacitance. D13 and D14 use C375439 blue and C21260817 red respectively. Check polarity and brightness at low drive. Recheck the placement preview for all five rotated substitutions. The FPGA, simultaneous ADC, bridges and current amplifiers still cost $83.76 per board at two units. The cheaper FPGA examined loses connected balls. The 12-bit ADS7253IPW quote was higher than the 14-bit ADC. Keep the encoder, protection, precision ladder, rated shunts and all ten bus capacitors.

## R044 copper update

The former 0.20 mm [TI example](https://www.ti.com/lit/ds/symlink/lmg2100r044.pdf) pattern is now 15 thermal holes per device with 0.30 mm drills and 0.60 mm lands. This is a custom departure from the recommended land pattern. Obtain explicit DFM approval for via classification, fill, copper cap planarity, solder paste and X-ray void criteria. The smallest ordinary vias have 0.075 mm nominal rings. Review registration and the 0.20 mm general drill clearance. ENABLE goes around the U101 field, increasing its total routed length from 60.827 to 66.803 mm. Check enable timing and switching pickup. Five additional VIN vias connect the top feed to parallel bottom and L4 copper on the connector side of R1. No shunt bypass. A trial L4 BUS pour was discarded due to projected switching-node overlap.

At 100 °C the [DC network](../DC-loss.csv) predicts 0.580 W copper at 15 A plus 0.225 W in R1 versus 0.869 W copper previously. The [phase model](../Phase-loss.csv) predicts 0.481 W copper at 15 A RMS per phase versus 0.563 W previously. These are independent stress cases. The mesh assumes ideal terminals, nominal films and 20 µm plating. It does not model via-fill conduction, solder, device heat spreading or a continuous current rating.

For the [PWM study](../PWM-study.csv) at 42 V, 12 A phase RMS and 100 °C junction, 125 to 80 kHz reduces typical R044 bridge loss from 3.536 to 3.203 W. At 50 µH the estimated phase ripple rises from 1.12 to 1.75 A peak to peak. At 32 µF effective bus capacitance, ripple rises from 1.06 to 1.66 V peak to peak. Evaluate 80, 100 and 125 kHz against the actual motor, DC link, EMI and temperature before adopting a lower rate. No firmware changes or thermal qualification.

## Release review · 18 December

The 100 V buck replaces the 60 V front end. R044 remains a 36 V nominal, 42 V charged design. The new full purchase estimate increases by $12.95 for two versus the previous R044 estimate. U40 and L40 alone total $15.31 for two before removing the former parts. Request a fresh quote, including feeder costs. The additional power circuitry raises the full order from 71 to 74 codes despite consolidation.

- R11 shares Basic C25900 (4.7 kΩ) with six other resistors. Expect about 19% higher LED current at fixed forward voltage. Check brightness.
- R52 uses Basic C23242. R54 uses existing Basic C25744. R53 and R55 are 1% Extended parts C22827 and C23172. Keep precision feedback and measurement networks. Verify UVLO thresholds across temperature and GATE5 ripple at the load extremes.
- U40 has a 270° library offset from the nine-pad comparison. Verify orientation, exposed pad, L40 axis and clearance to the enclosure in the assembly preview and first article. Recheck Y1 polarity.
- Send [the hole list](Thermal-drills.csv) for CAM review. The 45 holes are T2 ComponentDrill in the PTH file. Have JLC confirm all 45 as [filled and plated over](https://jlcpcb.com/help/article/via-in-pad-pofv-guide) before manufacture. Ordinary via treatment alone may miss them. Run thermal_drills.py after updating the geometry snapshot and exporting the archive.
- Apply the new H1 clock assignment in place of B13. H1 is the positive bank 34 MRCC per the [S25 pin table](https://www.xilinx.com/content/dam/xilinx/support/packagefiles/s7packages/xc7s25csga225pkg.txt). Verify clock resources, timing and bank voltages in Vivado before ordering. Scope the bridges and shutdown with the motor current limited. Check all three phases before full load.

| Routed network | Previous mm / vias | Current mm / vias |
|---|---:|---:|
| Y1 to FPGA | 20.992 / 2 | 5.377 / 0 |
| ENABLE | 68.954 / 2 | 66.803 / 2 |
| OC_OK | 74.817 / 5 | 74.641 / 5 |
| Six PWM inputs combined | 143.295 / 18 | 139.816 / 17 |
| Longest PWM | 30.336 / 3 | 26.782 / 4 |

ENABLE projected area over a plane window falls from 0.296 to 0.100 mm². OC_OK changes only locally to clear U high PWM. U low and both W inputs are longer. See [individual lengths](../Route-lengths.csv) and [return geometry](../Return-screen.csv). These are geometric screens. Measure edge ringing, false trips and relative delays. The stricter clearance screen still flags six 0.15 mm package gaps at the three INA241 devices. Confirm with CAM. The 15 A DC path estimate including R1 rises from 0.773 to 0.805 W. Validate with four-wire drop measurements and a hot motor soak in the actual enclosure.
