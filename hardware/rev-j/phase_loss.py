"""Run python3 phase_loss.py < phase.json > Phase-loss.csv with NumPy, SciPy and Shapely 2."""
import csv
import json
import sys
import numpy as np
import shapely as sh
from scipy import sparse
from scipy.sparse.linalg import spsolve

# All geometry in mm. Conductance in S, resistance in ohm.
RHO = 1.7241e-5 * (1 + .00393 * (100 - 20))
Z = (0, .55, 1.05, 1.60)
PLATING = .020

def union(rings):
    return sh.union_all([sh.Polygon(p[0], p[1:]).buffer(0) for p in rings])

def solve(path, pitch, inner, depths=Z):
    films = (.035, *([inner] * (len(depths)-2)), .035)
    terminals = [[union(s) for s in group] for group in path['contacts']]
    zones = [union(s) for s in path['copper']]
    vias = path['vias']
    bounds = sh.union_all(zones + terminals[0] + terminals[1]).bounds
    x, y = np.mgrid[bounds[0]-.4:bounds[2]+.4:pitch, bounds[1]-.4:bounds[3]+.4:pitch]
    # 0 and 1 are ideal component contacts. Each via land gets an equipotential
    # node on each intersected sheet. No ideal short through a plated barrel.
    count = 2
    ends = [[] for _ in vias]
    edges = []
    for j, thickness in enumerate(films):
        if not thickness:
            continue
        shape = sh.union_all([zones[j], terminals[0][j], terminals[1][j]])
        if shape.is_empty:
            continue
        mask = sh.intersects_xy(shape, x, y)
        nodes = np.full(mask.shape, -1, dtype=int)
        for k, contact in enumerate(terminals):
            nodes[sh.intersects_xy(contact[j], x, y)] = k
        for k, (vx, vy, drill, land) in enumerate(vias):
            r2 = (x-vx)**2 + (y-vy)**2
            disk = r2 <= (land/2)**2
            if not (mask & disk).any():
                continue
            # Treat the annular land as equipotential, including the hole boundary.
            mask |= disk
            nodes[disk] = count
            ends[k].append((count, depths[j]))
            count += 1
        free = mask & (nodes < 0)
        nodes[free] = np.arange(count, count + free.sum())
        count += free.sum()
        for a, b in [(nodes[:-1], nodes[1:]), (nodes[:, :-1], nodes[:, 1:])]:
            sel = (a >= 0) & (b >= 0) & (a != b)
            edges.append((a[sel], b[sel], np.full(sel.sum(), thickness/RHO)))
    barrels = []
    for (_, _, drill, _), lands in zip(vias, ends):
        for (a, za), (b, zb) in zip(lands, lands[1:]):
            g = np.pi * drill * PLATING / (RHO * (zb-za))
            barrels.append((a, b, g))
            edges.append(([a], [b], [g]))
    i, j, g = [np.concatenate(col) for col in zip(*edges)]
    adj = sparse.coo_matrix((g, (i, j)), shape=(count, count)).tocsr()
    adj = adj + adj.T
    _, labels = sparse.csgraph.connected_components(adj)
    assert labels[0] == labels[1], path['net']
    free = np.where((labels == labels[0]) & (np.arange(count) >= 2))[0]
    lap = sparse.diags(adj.sum(axis=1).A1) - adj
    volts = np.zeros(count)
    volts[0] = 1
    volts[free] = spsolve(lap[free][:, free], adj[free, 0].toarray().ravel())
    current = lap @ volts
    assert current[0] > 0 and abs(current[0] + current[1]) < 1e-6
    peak = max([abs(volts[a]-volts[b])*g for a, b, g in barrels] + [0])
    return 1000/current[0], peak/current[0]

def main():
    data = json.load(sys.stdin)
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow('variant phase pitch_mm L3_L4_um input_mohm output_mohm copper_mohm max_barrel_A_at_12A drop_mV_at_12A W_at_10A W_at_12A W_at_15A W_at_20A A_at_250mW'.split())
    for v, phases in data.items():
        for ph, paths in phases.items():
            for pitch in [.10, .05, .025]:
                for inner in ([0, .0175, .035] if v=='044' else [0, .0175]):
                    parts = [solve(path, pitch, inner) for path in paths]
                    r = sum(x[0] for x in parts)
                    values = [parts[0][0], parts[1][0] if len(parts)>1 else 0, r,
                              12*max(x[1] for x in parts), 12*r,
                              *[a*a*r/1000 for a in (10, 12, 15, 20)], (250/r)**.5]
                    writer.writerow([v, ph, pitch, inner*1000, *[round(x, 5) for x in values]])

if __name__ == '__main__':
    main()
