"""Run with KiCad 10 Python on filled boards. Checks physical connectivity only."""
from collections import Counter
from pathlib import Path

import pcbnew as pcb

root = Path(__file__).resolve().parent
sources = {"CORE": ("L43", "2"), "AUX18": ("U44", "5"),
           "V33": ("L42", "2"), "GND": ("TP11", "1")}
for variant in ("026", "044"):
    board = pcb.LoadBoard(str(root / variant / f"Rev-J-{variant}.kicad_pcb"))
    board.BuildConnectivity()
    connectivity = board.GetConnectivity()
    parts = {fp.GetReference(): fp for fp in board.GetFootprints()}
    counts = Counter()
    caps = [f"C{i}" for i in range(1001, 1023)]
    for net, (ref, number) in sources.items():
        source = parts[ref].FindPadByNumber(number)
        assert source.GetNetname() == net
        connected = connectivity.GetConnectedItems(source)
        assert any(isinstance(i, pcb.ZONE) and i.GetNetname() == net for i in connected)
        pads = {(item.GetParentFootprint().GetReference(), item.GetNumber())
                for item in connected if isinstance(item, pcb.PAD)}
        for name in ["U10", *caps]:
            for pad in parts[name].Pads():
                if pad.GetNetname() != net:
                    continue
                assert (name, pad.GetNumber()) in pads, (variant, net, name, pad.GetNumber())
                counts[net if name == "U10" else "bypass"] += 1
    assert counts == {"CORE": 10, "AUX18": 3, "V33": 13, "GND": 39, "bypass": 44}, counts
    print(variant, dict(counts))
