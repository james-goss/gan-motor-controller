# Circular option with low-profile contacts

This alternative keeps the full Ø50 circle. Its J1 and J2 are two separate [KYOCERA AVX 709296001025006 contacts](https://datasheets.kyocera-avx.com/Poke_Home_Single_70-9296.pdf) that accept stripped leads horizontally. There is no single keyed mating plug. The metal parts are exposed. Provide polarity protection, insulation, retention and independent strain relief. The catalog rates this family for five insertion cycles. The latest 025 table lists 14 A with 18 AWG, 12 A with 20 AWG and 2 mm maximum insulation diameter. The [older footprint drawing on printed page 87](https://static.chipdip.ru/lib/753/DOC031753087.pdf#page=88) predates revisions to wire acceptance. Confirm the exact purchased part with AVX. Avoid relying on the 18 AWG figure without checking that revision.

![Circular fallback](Rev-E-026-top.png)

Each variant has 126 footprints, a nominal 2.5 mm DC contact height, two phase shunts, the separate DC-link shunt and the same thermal reserves. The 026 and 044 subdirectories each contain the original placement, DRC report and library files. Use this folder's own carrier and cover. The DC shunt sits farther out and the buck inductor is farther from the encoder here. See the [main study](../README.md) for assumptions and validation limits. No routed circuits.
