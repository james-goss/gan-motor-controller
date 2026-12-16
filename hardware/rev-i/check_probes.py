"""Run with KiCad 10 Python after routing or updating from the schematic."""
import csv
from pathlib import Path

import pcbnew as pcb

root = Path(__file__).resolve().parent
with (root / "Test-points.csv").open() as stream:
    probes = {row["Test point"]: row for row in csv.DictReader(stream)}

for variant in ("026", "044"):
    board = pcb.LoadBoard(str(root / variant / f"Rev-I-{variant}.kicad_pcb"))
    board.BuildConnectivity()
    connectivity = board.GetConnectivity()
    points = {fp.GetReference(): fp for fp in board.GetFootprints()
              if fp.GetReference().startswith("TP")}
    assert points.keys() == probes.keys(), variant
    for ref, fp in points.items():
        row = probes[ref]
        pad, = fp.Pads()
        flags = pcb.FP_BOARD_ONLY | pcb.FP_EXCLUDE_FROM_POS_FILES | pcb.FP_EXCLUDE_FROM_BOM
        assert fp.GetAttributes() & flags == flags, ref
        back = row["Face"] == "B"
        assert fp.IsFlipped() == back, ref
        assert pad.IsOnLayer(pcb.B_Mask if back else pcb.F_Mask), ref
        assert not any(pad.IsOnLayer(layer) for layer in (pcb.F_Paste, pcb.B_Paste)), ref
        assert pad.GetNetname() == row["KiCad net"], ref
        assert pad.GetSize().x == pad.GetSize().y == pcb.FromMM(1), ref
        for axis in "XY":
            actual = getattr(pad.GetPosition(), axis.lower())
            assert actual == round((100 + float(row[axis + " mm"])) * 1e6), ref
        connected = connectivity.GetConnectedItems(pad)
        pads = {item.GetParentFootprint().GetReference() + "." + item.GetNumber()
                for item in connected if isinstance(item, pcb.PAD)}
        assert row["Connected pad"] in pads, (variant, ref, row["Connected pad"])
        if row["Signal"] == "GND":
            assert any(isinstance(item, pcb.ZONE) and item.GetNetname() == "GND"
                       for item in connected), (variant, ref, "missing plane")
    print(f"R{variant} verified {len(points)} local connections, mask, paste, assembly flags and ground access")
