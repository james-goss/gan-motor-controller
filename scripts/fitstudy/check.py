import sys, math, importlib
sys.path.insert(0, __import__('os').path.dirname(__file__))
import fit_parts as fpm
importlib.reload(fpm)
from shapely.geometry import Polygon, Point, MultiPoint
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

R = fpm.R_BOARD
EDGE = 0.3

def poly(p):
    if p.get('round'):
        return Point(p['x'], p['y']).buffer(p['cw'] / 2, 64)
    w, h = p['cw'] / 2, p['ch'] / 2
    pts = [fpm.rot_xy(x, y, p['rot']) for x, y in ((-w, -h), (w, -h), (w, h), (-w, h))]
    return Polygon([(p['x'] + a, p['y'] + b) for a, b in pts])

import json, os
parts = json.load(open('os.path.join(os.path.dirname(__file__),'..','..','hardware','fit-study','placement.json')')) if os.environ.get('USEJSON') else fpm.PARTS
for p in parts: p['poly'] = poly(p)
board = Point(0, 0).buffer(R - EDGE, 256)
issues = []
for p in parts:
    if not p['edge_ok'] and not board.contains(p['poly']):
        issues.append('EDGE  %s sticks out by %.2f mm' % (p['ref'], p['poly'].difference(board).area ** 0.5))
for side in 'FB':
    sp = [p for p in parts if side in p['side']]
    for i in range(len(sp)):
        for j in range(i + 1, len(sp)):
            a, b = sp[i], sp[j]
            inter = a['poly'].intersection(b['poly']).area
            if inter > 0.01:
                issues.append('OVERLAP %s  %s / %s  %.2f mm2' % (side, a['ref'], b['ref'], inter))
# thermal patch: convex hull of each bridge's LMG + bulk caps, on the bottom side
therm = []
for name, k, th, sh in fpm.BRIDGES:
    n = k * 100
    refs = ['U%d' % (n+1), 'C%d' % (n+9), 'C%d' % (n+10), 'C%d' % (n+4), 'C%d' % (n+6)]
    therm.append(unary_union([p['poly'] for p in parts if p['ref'] in refs]).convex_hull.buffer(0.5))
therm = unary_union(therm)
for p in parts:
    if p['side'] == 'B' and p['poly'].intersection(therm).area > 0.01:
        issues.append('THERMAL %s on the bottom pad patch' % p['ref'])
# encoder keep-out on the bottom: r 4.5 mm, only the encoder and its caps
enc = Point(0, 0).buffer(4.8)
for p in parts:
    if 'B' in p['side'] and p['ref'] not in ('U30', 'C30', 'C31') and p['poly'].intersection(enc).area > 0.01:
        issues.append('ENCODER keep-out hit by %s' % p['ref'])
# BGA shadow on the bottom: only FPGA decoupling
f = [p for p in parts if p['ref'] == 'U10'][0]
shadow = f['poly']
for p in parts:
    if 'B' in p['side'] and not p['ref'].startswith('C10') and p['poly'].intersection(shadow).area > 0.01:
        issues.append('BGA shadow hit by %s' % p['ref'])

area = math.pi * R * R
for side in 'FB':
    used = unary_union([p['poly'] for p in parts if side in p['side']]).area
    print('side %s: courtyards %.0f mm2 of %.0f (%.0f%%)' % (side, used, area, 100 * used / area))
print('thermal patch %.0f mm2' % therm.area)
print('\n'.join(issues) or 'no issues')
print('tallest:', sorted(((p['h'], p['ref']) for p in parts), reverse=True)[:4])

def draw(ax, side, title):
    ax.add_patch(plt.Circle((0, 0), R, fill=False, lw=1.5))
    for p in parts:
        if side not in p['side']: continue
        x, y = p['poly'].exterior.xy
        both = p['side'] == 'FB'
        col = '#d55' if both else ('#36c' if side == 'F' else '#3a6')
        ax.fill(x, [-v for v in y], alpha=0.35, color=col, lw=0.6, ec='k')
        if p['cw'] * p['ch'] > 8:
            ax.text(p['x'], -p['y'], p['ref'], ha='center', va='center', fontsize=5)
    if side == 'B':
        for g in getattr(therm, 'geoms', [therm]):
            x, y = g.exterior.xy; ax.plot(x, [-v for v in y], 'r--', lw=0.8)
        ax.add_patch(plt.Circle((0, 0), 4.8, fill=False, ls=':', color='m'))
    ax.set_aspect('equal'); ax.set_xlim(-24, 24); ax.set_ylim(-24, 24); ax.set_title(title, fontsize=9)
    ax.grid(alpha=0.2)

fig, axs = plt.subplots(1, 2, figsize=(12, 6))
draw(axs[0], 'F', 'Top (away from motor)')
draw(axs[1], 'B', 'Bottom (faces motor), viewed from top side')
plt.tight_layout(); plt.savefig('os.path.join(os.path.dirname(__file__),'..','..','hardware','fit-study','fit-model.png')', dpi=110)
