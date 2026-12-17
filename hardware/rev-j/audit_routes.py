"""Run under KiCad Python. Screen all routed nets for excess length and layer changes.
Use filled-geometry models for nets served by pours, especially the phase conductors.
"""
import csv
import math
from collections import defaultdict
from pathlib import Path
import pcbnew as pcb

root = Path(__file__).resolve().parent

def span(points):
    # Euclidean minimum spanning tree on pad centres, including all branches.
    remaining = set(points)
    if not remaining:
        return 0.
    first = remaining.pop()
    dist = {p: math.dist(p, first) for p in remaining}
    total = 0.
    while dist:
        nearest = min(dist, key=dist.get)
        total += dist.pop(nearest)
        for p, d in dist.items():
            dist[p] = min(d, math.dist(nearest, p))
    return total

def audit(folder, v):
    board = pcb.LoadBoard(str(next((folder/v).glob('*.kicad_pcb'))))
    pads, runs, holes = defaultdict(list), defaultdict(list), defaultdict(list)
    pours = {z.GetNetname() for z in board.Zones() if not z.GetIsRuleArea()}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            pads[p.GetNetname()].append(tuple(c/1e6 for c in p.GetPosition()))
    for t in board.GetTracks():
        if isinstance(t,pcb.PCB_VIA):
            holes[t.GetNetname()].append(t.GetDrillValue()/1e6)
        else:
            runs[t.GetNetname()].append((t.GetLength()/1e6,t.GetWidth()/1e6))
    result = {}
    for net in sorted(set(runs)|set(holes)|pours|{n for n in pads if len(pads[n])>1}):
        if not net:continue
        length = sum(a for a,b in runs[net])
        baseline = span(pads[net])
        ratio = length/baseline if baseline and net not in pours else None
        flags = []
        if net in pours:flags.append('fill')
        if ratio and ratio>1.6 and length-baseline>3:flags.append('detour')
        if net not in pours and len(holes[net])>=4:flags.append('vias')
        result[net]=[len(pads[net]), round(baseline,3), round(length,3), len(holes[net]),
                     min((b for a,b in runs[net]),default=''),round(ratio,3) if ratio else '',
                     '+'.join(flags)]
    return result

if __name__ == '__main__':
    with (root/'Routing-audit.csv').open('w',newline='') as file:
        out=csv.writer(file,lineterminator='\n')
        out.writerow('Variant Net Pads MST_mm Track_mm Vias Min_track_mm Ratio Screen Rev_I_mm Rev_I_vias'.split())
        for v in ('026','044'):
            old=audit(root.parent/'rev-i',v)
            new=audit(root,v)
            if v=='026':
                assert old.keys()-new.keys()=={'Net-(D5-K)','Net-(U40-CB)'}
                assert new.keys()-old.keys()=={'Net-(C44-Pad2)'} | {
                    'Net-(U40-'+pin+')' for pin in ('SW','BST','VCC','UVLO','RON')}
            else:
                assert old.keys()==new.keys()
            for n,r in new.items():
                previous=old[n][2:4] if n in old else ['','']
                out.writerow([v,n,*r,*previous])
