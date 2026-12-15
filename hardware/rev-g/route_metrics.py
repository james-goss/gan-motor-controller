"""KiCad 10 Python. Export segment sums. Branches count, barrels and zone paths do not."""
import csv
from collections import defaultdict
from pathlib import Path
import pcbnew as pcb

root = Path(__file__).resolve().parent
layers = [pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.In3_Cu, pcb.In4_Cu, pcb.B_Cu]
with (root / 'Route-lengths.csv').open('w', newline='') as file:
    out = csv.writer(file, lineterminator='\n')
    out.writerow(['Variant', 'Net', 'Vias', 'Track sum mm'] + [f'L{i} mm' for i in range(1, 7)])
    for v in ('026', '044'):
        board = pcb.LoadBoard(str(root / v / f'Rev-G-{v}.kicad_pcb'))
        rows = defaultdict(lambda: [0] * 7)
        for track in board.GetTracks():
            row = rows[track.GetNetname()]
            if isinstance(track, pcb.PCB_VIA):
                row[0] += 1
            else:
                row[1 + layers.index(track.GetLayer())] += track.GetLength()
        for name, (vias, *lengths) in sorted(rows.items()):
            out.writerow([v, name, vias] + [round(i / 1e6, 3) for i in [sum(lengths), *lengths]])
