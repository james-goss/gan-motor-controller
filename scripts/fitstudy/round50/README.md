# 50 mm round layout scripts (fit study rev C)

Plain Python + shapely, no KiCad needed. They place parts using the real KiCad courtyards in `fps.json`
(parsed from the rev A KiCad board with `parsepcb.py`).

- `layout50.py`: one bridge cell (LMG2100, hot-loop caps, bulk caps, shunt, phase lead, gate logic and INA241
  underneath), repeated at 344, 90 and 196 degrees (y down).
- `misc50.py`: FPGA, holes, encoder and the part groups between the bridges.
- `mk.py`: builds `plL.json` and the thermal-patch zones. `chk.py pl.json`: courtyard overlap check per side,
  through-holes counted on both sides.
- `pl.json`: the final placement (hand-tidied). It is copied into `hardware/fit-study/placement.json`.
