"""Layout lint for generated sheets: text overlapping parts, wires or other text,
wires running through parts, and overlapping wires.

usage: python3 lint.py SHEET.kicad_sch SHEET.svg [--long MM]
Text extents come from the SVG that kicad-cli plots (stroked text, exact);
wires and symbol graphics come from the .kicad_sch file.
"""
import sys, re, math
import xml.etree.ElementTree as ET
sys.path.insert(0, __file__.rsplit('/', 2)[0])
from netparse import parse, find, one
from sexp import xform

E = 0.12   # tolerance, mm


def fl(v):
    return float(v)


# ---------------- SVG text boxes ----------------
def svg_texts(path):
    ns = '{http://www.w3.org/2000/svg}'
    root = ET.parse(path).getroot()
    out = []

    def walk(el, tf):
        t = el.get('transform')
        if t:
            m = re.match(r'rotate\(([-\d.]+) ([-\d.]+) ([-\d.]+)\)', t)
            if m:
                tf = tf + [tuple(map(float, m.groups()))]
        if el.tag == ns + 'g' and el.get('class') == 'stroked-text':
            d = el.find(ns + 'desc')
            txt = d.text if d is not None else ''
            xs, ys = [], []
            for p in el.iter(ns + 'path'):
                for x, y in re.findall(r'([-\d.]+) ([-\d.]+)', p.get('d', '')):
                    x, y = float(x), float(y)
                    for a, cx, cy in reversed(tf):
                        r = math.radians(a)
                        x, y = (cx + (x - cx) * math.cos(r) - (y - cy) * math.sin(r),
                                cy + (x - cx) * math.sin(r) + (y - cy) * math.cos(r))
                    xs.append(x); ys.append(y)
            if xs:
                out.append((txt, (min(xs), min(ys), max(xs), max(ys))))
            return
        for c in el:
            walk(c, tf)
    walk(root, [])
    return out


# ---------------- schematic geometry ----------------
def lib_geom(ls):
    """unit -> (graphic boxes, pins[(x,y,len,ang)]) in symbol space."""
    units = {}
    name = ls[1]
    for u in find(ls, 'symbol'):
        m = re.match(r'.*_(\d+)_(\d+)$', u[1])
        un = int(m.group(1))
        g, pins = units.setdefault(un, ([], []))
        for it in u[1:]:
            if not isinstance(it, list):
                continue
            k = it[0]
            if k == 'rectangle':
                s, e = one(it, 'start'), one(it, 'end')
                g.append([(fl(s[1]), fl(s[2])), (fl(e[1]), fl(e[2]))])
            elif k == 'polyline':
                pts = [(fl(p[1]), fl(p[2])) for p in find(one(it, 'pts'), 'xy')]
                g.append(pts)
            elif k == 'circle':
                c, r = one(it, 'center'), fl(one(it, 'radius')[1])
                g.append([(fl(c[1]) - r, fl(c[2]) - r), (fl(c[1]) + r, fl(c[2]) + r)])
            elif k == 'arc':
                g.append([(fl(one(it, kk)[1]), fl(one(it, kk)[2])) for kk in ('start', 'mid', 'end')])
            elif k == 'pin':
                at = one(it, 'at')
                hidden = any(isinstance(x, list) and x[0] == 'hide' for x in it) or 'hide' in it
                pins.append((fl(at[1]), fl(at[2]), fl(one(it, 'length')[1]), fl(at[3]) if len(at) > 3 else 0, hidden))
    return units


def sch_geom(path):
    t = parse(open(path).read())
    libs = {ls[1]: lib_geom(ls) for ls in find(one(t, 'lib_symbols'), 'symbol')}
    wires = []
    for w in find(t, 'wire') + find(t, 'bus'):
        pts = [(fl(p[1]), fl(p[2])) for p in find(one(w, 'pts'), 'xy')]
        wires += list(zip(pts, pts[1:]))
    rects = []
    for r in find(t, 'rectangle'):
        a, b = one(r, 'start'), one(r, 'end')
        rects.append((fl(a[1]), fl(a[2]), fl(b[1]), fl(b[2])))
    syms = []
    for s in find(t, 'symbol'):
        lid = one(s, 'lib_id')[1]
        at = one(s, 'at'); X, Y, rot = fl(at[1]), fl(at[2]), fl(at[3]) if len(at) > 3 else 0
        mir = one(s, 'mirror') is not None
        unit = int(one(s, 'unit')[1])
        ref = [p[2] for p in find(s, 'property') if p[1] == 'Reference'][0]
        geo = libs.get(lid, {})
        boxes, pinsegs, conn = [], [], []
        for un in (0, unit):
            g, pins = geo.get(un, ([], []))
            for shape in g:
                pts = [xform(x, y, X, Y, rot, mir) for x, y in shape]
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                boxes.append((min(xs), min(ys), max(xs), max(ys)))
            for px, py, ln, ang, hid in pins:
                if hid:
                    continue
                a = math.radians(ang)
                p0 = xform(px, py, X, Y, rot, mir)
                p1 = xform(px + ln * math.cos(a), py + ln * math.sin(a), X, Y, rot, mir)
                pinsegs.append((p0, p1)); conn.append(p0)
        syms.append((ref, lid, boxes, pinsegs, conn))
    return wires, syms, rects


# ---------------- geometry helpers ----------------
def seg_hits_box(a, b, bx, tol=E):
    x1, y1, x2, y2 = bx[0] + tol, bx[1] + tol, bx[2] - tol, bx[3] - tol
    if x1 >= x2 or y1 >= y2:
        return False
    (ax, ay), (bx_, by) = a, b
    if ay == by:
        return y1 < ay < y2 and min(ax, bx_) < x2 and max(ax, bx_) > x1
    if ax == bx_:
        return x1 < ax < x2 and min(ay, by) < y2 and max(ay, by) > y1
    return False


def box_overlap(p, q, tol=E):
    return min(p[2], q[2]) - max(p[0], q[0]) > tol and min(p[3], q[3]) - max(p[1], q[1]) > tol


def inside(p, q, tol=0.05):
    return p[0] >= q[0] - tol and p[1] >= q[1] - tol and p[2] <= q[2] + tol and p[3] <= q[3] + tol


def lint(sch, svg, long_mm=None):
    texts = svg_texts(svg)
    wires, syms, rects = sch_geom(sch)
    probs = []
    # page frame / title block texts sit outside the drawing area: skip those
    def frame(b):
        return b[1] < 12 or b[0] < 12 or (b[0] > 180 and b[1] > 170 and b[0] < 300) or (b[0] > 255 and b[1] > 255)
    T, seen = [], set()
    for s, b in texts:
        k = (s, tuple(round(v, 2) for v in b))
        if not frame(b) and s.strip() and k not in seen:
            seen.add(k); T.append((s, b))
    bodies = []
    for ref, lid, boxes, pinsegs, conn in syms:
        for bx in boxes:
            if (bx[2] - bx[0]) > 0.3 and (bx[3] - bx[1]) > 0.3:
                bodies.append((ref, bx))
    big = [(r, b) for r, b in bodies if (b[2] - b[0]) > 4.5 and (b[3] - b[1]) > 3.5]
    # 1. text over wires
    for s, b in T:
        for a, c in wires:
            # keep 0.2 mm clear along the wire; labels may sit just beside their own wire
            if a[1] == c[1]:
                bb = (b[0] - 0.2, b[1] + 0.05, b[2] + 0.2, b[3] - 0.05)
            else:
                bb = (b[0] + 0.05, b[1] - 0.2, b[2] - 0.05, b[3] + 0.2)
            if seg_hits_box(a, c, bb, 0):
                probs.append('text "%s" over wire %s-%s' % (s, a, c)); break
    # 2. text over text
    for i in range(len(T)):
        for j in range(i + 1, len(T)):
            if T[i][0] != T[j][0] and box_overlap(T[i][1], T[j][1], -0.3):
                probs.append('text "%s" overlaps text "%s"' % (T[i][0], T[j][0]))
    # 3. text over part graphics (pin names fully inside a big IC body are fine)
    for s, b in T:
        for ref, bx in bodies:
            if box_overlap(b, bx, -0.2):
                if any(inside(b, bb) for r2, bb in big if r2 == ref):
                    continue
                if ref.startswith('U') and re.match(r'^[A-Z]{0,2}\d{1,3}$', s) and not re.match(r'^[A-Z]+\d{2,3}$', s) or \
                        ref == 'U10' and re.match(r'^[A-Z]\d{1,2}$', s):
                    continue   # pin numbers beside an IC body
                probs.append('text "%s" over part %s' % (s, ref)); break
    # 4. wires through part bodies
    for a, c in wires:
        for ref, bx in bodies:
            if seg_hits_box(a, c, bx, 0.2):
                probs.append('wire %s-%s runs through %s' % (a, c, ref)); break
    # 5. wires lying on top of other wires (collinear overlap)
    for i in range(len(wires)):
        for j in range(i + 1, len(wires)):
            (a, b), (c, d) = wires[i], wires[j]
            if a[1] == b[1] == c[1] == d[1]:
                lo = max(min(a[0], b[0]), min(c[0], d[0])); hi = min(max(a[0], b[0]), max(c[0], d[0]))
            elif a[0] == b[0] == c[0] == d[0]:
                lo = max(min(a[1], b[1]), min(c[1], d[1])); hi = min(max(a[1], b[1]), max(c[1], d[1]))
            else:
                continue
            if hi - lo > E:
                probs.append('wires overlap: %s-%s and %s-%s' % (a, b, c, d))
    # 6. wires crossing pin lines they do not end on
    for a, c in wires:
        for ref, lid, boxes, pinsegs, conn in syms:
            for p0, p1 in pinsegs:
                if p0 in (a, c):
                    continue
                if (a[1] == c[1] and p0[0] == p1[0] and min(a[0], c[0]) < p0[0] < max(a[0], c[0])
                        and min(p0[1], p1[1]) < a[1] < max(p0[1], p1[1])) or \
                   (a[0] == c[0] and p0[1] == p1[1] and min(a[1], c[1]) < p0[1] < max(a[1], c[1])
                        and min(p0[0], p1[0]) < a[0] < max(p0[0], p1[0])):
                    probs.append('wire %s-%s crosses a pin of %s' % (a, c, ref))
    # 8. text or part graphics crossing a block outline
    def straddles(b, r):
        return box_overlap(b, r, 0) and not inside(b, r, 0)
    for s, b in T:
        for r in rects:
            if straddles(b, r) and not (b[1] < r[1] + 6 and b[0] < r[0] + 60 and inside(b, (r[0], r[1] - 2, r[2], r[3]), 0.5)):
                probs.append('text "%s" crosses block outline %s' % (s, r[:2])); break
    for ref, bx in bodies:
        for r in rects:
            if straddles(bx, r):
                probs.append('part %s crosses block outline %s' % (ref, r[:2])); break
    # 7. wire crossings (no junction): fewer is better
    H = [w for w in wires if w[0][1] == w[1][1]]; V = [w for w in wires if w[0][0] == w[1][0]]
    for a, b in H:
        for c, d in V:
            if min(a[0], b[0]) < c[0] < max(a[0], b[0]) and min(c[1], d[1]) < a[1] < max(c[1], d[1]):
                probs.append('crossing at (%.2f, %.2f)' % (c[0], a[1]))
    if long_mm:
        for a, c in wires:
            L = abs(a[0] - c[0]) + abs(a[1] - c[1])
            if L > long_mm:
                probs.append('long wire %.1f mm %s-%s' % (L, a, c))
    return sorted(set(probs))


if __name__ == '__main__':
    lm = None
    if '--long' in sys.argv:
        lm = float(sys.argv[sys.argv.index('--long') + 1])
    for p in lint(sys.argv[1], sys.argv[2], lm):
        print(p)
