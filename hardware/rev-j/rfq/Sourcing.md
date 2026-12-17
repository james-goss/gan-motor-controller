# R026 sourcing review – 17 December 2026

**Catalog matching complete. Purchasing on hold.** Use JLC-BOM.csv and Quote-CPL.csv as a pair. The 214 placements consolidate to 76 unique catalog codes. All 52 previously uncoded placements are assigned. No reservation, supplier approval or purchase has been made.

[Availability.csv](Availability.csv) records proposed parts, prior assignments and bare quantities before handling losses. The [JLC parts index](https://yaqwsx.github.io/jlcparts/data/manifest.json) is a third-party snapshot dated 2026-12-17 at 01:54 UTC. LCSC quantities come from separate product page snapshots. A blank means no matching observation. Zero means the source reported zero. Never add the two quantities. JLC-listed quantities can include global sourcing. Recheck stock, packaging, attrition, minimums, delivery and service eligibility in an actual quote. Confirm [consignment restrictions](https://jlcpcb.com/help/article/consignment-part-terms-conditions) before selecting a procurement route.

## Four supply exceptions

[Supply-review.csv](Supply-review.csv) contains the lines without evidence of enough JLC index quantity for ten boards. The other 207 placements meet this numerical screen only.

- U101, U201, U301 need 15 or 30 [TI LMG2100R026VBNR](https://www.ti.com/product/LMG2100R026/part-details/LMG2100R026VBNR) for five or ten boards. LCSC showed zero. Obtain written allocation and a ship date from TI or an authorized distributor before committing the build. Do not fit R044 or substitute a different land pattern.
- U5 needs five or ten [INA241A3IDGKR](https://www.mouser.com/en/ProductDetail/Texas-Instruments/INA241A3IDGKR?qs=Imq1NPwxi74xNNf76i3QPg%3D%3D). LCSC showed zero. Request an authorized distributor quote for the exact DGK gain variant.
- U103/U203 require ten or twenty [INA241A2IDGKR](https://www.lcsc.com/product-detail/C36752877.html). The JLC index showed two and LCSC showed 180. Confirm sourcing through the assembler. Reject A3 and DDF substitutions.
- U45 requires five or ten [W25Q16JVUXIQ](https://www.lcsc.com/product-detail/C2843335.html). LCSC listed 3,438. Confirm the USON 3 × 2 mm suffix and exposed pad before release.

## Match decisions for first article review

- R132/R133 and R134 are a set. The 549 kΩ 0402 options found were 1%. Use two 54.9 kΩ and one 1 kΩ, all 0.1%. The ratio stays 110.8 and the nominal monitor threshold stays 44.32 V. The divider dissipates 15.9 mW at 42 V versus 1.6 mW previously. Do not mix revisions. Precision 1 kΩ R134 is separate from R13. Other precision values retain 0.1% and the buck timing and UVLO resistors have 75 V working voltage.
- C106/C206/C306 use the 0603 220 nF 100 V X7S ordering variant ending in A01. Check DC bias and effective capacitance. C44 uses a stocked 3.3 nF 50 V X7R. Check FB ripple with this part.
- L40 is Würth 74438356220. L42 and L43 are proposed Sunlord SPH202012 2.2 µH and 1 µH parts. The [Sunlord drawing, p. 2](https://xonstorage.z8.web.core.windows.net/pdf/sunlord_sph202012h6r8mt_apr22_xonlink.pdf#page=2) specifies a 2.0 × 2.0 mm body, 1.2 mm maximum height and pads 0.70 × 2.0 mm with 0.65 mm gap. The existing pads are 0.65 × 2.0 mm with 0.70 mm gap. Both have 1.35 mm pitch. Ask the assembler to approve the 0.025 mm reduction per side. Check saturation at peak current and during overload.
- All shunts use Vishay WSL25121L000FEA18, 1 mΩ 1%, 2 W in 2512. Verify land overlap, pulse rating and hot drift. At 275 ppm/K a 75 K rise could move gain by 2.06% before initial tolerance. Measure offset and gain hot and cold.
- [Y1](https://jlcpcb.com/api/file/downloadByFileSystemAccessId/8589837926768553984) is a 3.3 V 100 MHz CMOS oscillator with enable, GND, output and VDD on pins 1–4. [Y2](https://jlcpcb.com/api/file/downloadByFileSystemAccessId/8756945724217413632) is an 8 MHz 12 pF crystal. Two 22 pF capacitors give 11 pF before parasitics. Verify startup and ESR margin. D10 is amber-orange at 605 nm, D11/D12 green, D13 blue and D14 red. Check low-current brightness and cathode orientation.
- Other existing assignments updated to indexed order codes include J1, J4, U20 reel packaging, U30, U42/U43, R53 and C44. Confirm plug orientation, pin 1, terminal lengths and mechanical fit. Supply-review.csv is a stock screen and does not replace the fit checks above.
