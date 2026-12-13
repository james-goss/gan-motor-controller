# Power board (single axis)

KiCad 10 schematic for the rev A GaN power board. Spec: the requirements spec doc and plan v0.4.

| Sheet | Status |
|---|---|
| Half-bridge ×3 (phases U, V, W) | Drafted, awaiting review |
| Power input and DC bus | To do |
| Current sensing (AMC1306) | To do |
| Protections (overcurrent, gate enable, TVS) | To do |
| Aux supplies | To do |
| Board-to-board connector | To do |

- Every BOM part carries `LCSC` and `MPN` fields (JLC assembly).
- Project symbols live in `lib/gan_power.kicad_sym`. The LMG2100 footprint (`gan_power:TI_VQFN-17_RAR0017A`) is still to draw.
- Root-sheet PWR_FLAGs and loose labels are temporary until the other sheets exist, so ERC is not clean yet.
- `scripts/schgen/` drafted the first layout. Once you edit in KiCad, the KiCad files are the source of truth.
