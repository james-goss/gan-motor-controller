# Hardware

KiCad 10 project files.

## Boards

| Folder | Board | Status |
|---|---|---|
| [Rev J](rev-j/) | Mirrored U/W shunt reroute and all-net comparison | Routed, qualification pending |
| [Rev I](rev-i/) | 10S simplified controller, two quad comparators, 207 placements | Routed, brownout and thermal review |
| [Rev H](rev-h/) | 10S, 36 V nominal, 15 A continuous DC input target | Routed, protection and thermal review |
| [Rev G](rev-g/) | 55 mm integrated controller, supervised reset and revised ADC routing | Routed, engineering review |
| [Rev F](rev-f/) | Previous integrated controller | Archived comparison |
| [`power-board/`](power-board/) | Old two-board design: single-axis GaN power board | Superseded 14 Dec 2026, kept for reference |

## Layout

- One KiCad project per board, in its own subfolder.
- Keep project-specific symbols, footprints and 3D models inside that subfolder, so the project opens anywhere.

## Checks

GitHub runs ERC on every schematic and DRC on every PCB. A check fails on any error or warning, so fix or deliberately exclude each one in KiCad before pushing.

## Notes

- Commit `.kicad_pro`, `.kicad_sch` and `.kicad_pcb` files. `.kicad_prl` (local view settings) is ignored.
- Gerbers and other fab outputs go in a `fab/` subfolder only when ordering a board.
