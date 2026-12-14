"""Build hardware/power-board/power-board.kicad_pcb from the schematic netlist and place every part.

Run with KiCad's bundled Python (it has the pcbnew module):
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 scripts/pcbgen/place.py
It exports the netlist with kicad-cli, loads each footprint from the project or stock libraries,
sets fields and pad nets, draws the 47 x 47 mm outline and places parts from PLACE below.
Placement only: no tracks, no zones. `--dump` lists parts and courtyard sizes instead.
"""
import os, sys, subprocess, tempfile
import pcbnew
from pcbnew import FromMM, VECTOR2I

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PRJ = os.path.join(REPO, 'hardware', 'power-board')
KICAD = '/Applications/KiCad/KiCad.app/Contents'
CLI = KICAD + '/MacOS/kicad-cli'
STOCK_FP = KICAD + '/SharedSupport/footprints'
LIBS = {'gan_power': os.path.join(PRJ, 'lib', 'gan_power.pretty')}

OX, OY, W = 100.0, 100.0, 47.0      # board top-left and size, mm
HOLES = [(3.5, 3.5), (43.5, 3.5), (3.5, 43.5), (43.5, 43.5)]


# ---------------------------------------------------------------- netlist
def sexp(text):
    out, stack, i, n = [], [], 0, len(text)
    cur = out
    while i < n:
        c = text[i]
        if c == '(':
            stack.append(cur); new = []; cur.append(new); cur = new; i += 1
        elif c == ')':
            cur = stack.pop(); i += 1
        elif c == '"':
            j = i + 1; buf = []
            while text[j] != '"':
                if text[j] == '\\': j += 1
                buf.append(text[j]); j += 1
            cur.append(''.join(buf)); i = j + 1
        elif c.isspace():
            i += 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in '()': j += 1
            cur.append(text[i:j]); i = j
    return out[0]

def find(node, key):
    return [x for x in node if isinstance(x, list) and x and x[0] == key]

def val(node, key, default=''):
    f = find(node, key)
    return f[0][1] if f and len(f[0]) > 1 else default

def read_netlist():
    path = os.path.join(tempfile.gettempdir(), 'power-board.net')
    subprocess.run([CLI, 'sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', path,
                    os.path.join(PRJ, 'power-board.kicad_sch')], check=True, capture_output=True)
    t = sexp(open(path).read())
    comps = {}
    for c in find(find(t, 'components')[0], 'comp'):
        ref = val(c, 'ref')
        fields = {val(f, 'name'): (f[2] if len(f) > 2 and isinstance(f[2], str) else '')
                  for f in find(find(c, 'fields')[0], 'field')} if find(c, 'fields') else {}
        sp = find(c, 'sheetpath')[0]
        comps[ref] = dict(value=val(c, 'value'), fp=val(c, 'footprint'), fields=fields,
                          path=val(sp, 'tstamps') + val(c, 'tstamps'),
                          dnp=any(p[1] == 'dnp' for p in find(c, 'property')),
                          exclude_bom=any(p[1] == 'exclude_from_bom' for p in find(c, 'property')))
    nets = []
    for nt in find(find(t, 'nets')[0], 'net'):
        nets.append((val(nt, 'name'), [(val(nd, 'ref'), val(nd, 'pin')) for nd in find(nt, 'node')]))
    return comps, nets

def load_fp(libid):
    lib, name = libid.split(':')
    path = LIBS.get(lib) or os.path.join(STOCK_FP, lib + '.pretty')
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise RuntimeError('footprint not found: ' + libid)
    return fp


# ---------------------------------------------------------------- placement
# ref: (x, y, rotation in degrees), mm from the board top-left. Every part is on the top side.
PLACE = {}

def P(ref, x, y, rot=0):
    PLACE[ref] = (x, y, rot)

def placement():
    # mounting holes 3.5 mm in from each edge; board-to-board header on the north edge
    for i, (x, y) in enumerate(HOLES):
        P('H80%d' % (i + 1), x, y)
    P('J801', 23.5, 4.4, 90)
    # x 9-38, y 7.6-15.4 under J801 stays free (room for a later fast overvoltage trip)

    # three phases, 10 mm pitch: logic strip (y 15-19.6), bridge (y 22), hot loop and bridge caps (y 25-32)
    for k, bx in ((1, 13.5), (2, 23.5), (3, 33.5)):
        u, r, c = 'U%d0%%d' % k, 'R%d0%%d' % k, 'C%d0%%d' % k
        P(u % 1, bx, 22.0, 0)                     # LMG2100: logic pins north, SW west, PGND middle, VIN east
        P(u % 2, bx, 16.6, 0)                     # AND gate straight above the bridge inputs
        P(r % 1, bx - 2.92, 16.6, 90)             # PWM_H / PWM_L pull-downs on the input side
        P(r % 2, bx - 3.98, 16.6, 90)
        P(c % 8, bx + 2.88, 16.6, 90)             # AND gate VCC cap
        P('TP%d01' % k, bx + 4.44, 16.4)          # HI / LI test points
        P('TP%d02' % k, bx + 4.44, 18.6)
        P(c % 1, bx - 3.35, 19.9, 90)             # VCC-AGND caps, 100n nearest
        P(c % 2, bx - 4.4, 20.8, 90)
        P('NT%d01' % k, bx - 3.1, 22.1, 90)       # AGND-GND tie beside the AGND corner
        P(c % 3, bx + 3.35, 20.9, 90)             # bootstrap at HB/HS (east side)
        P('TP%d03' % k, bx - 4.1, 24.0)           # SW test point
        # hot loop: caps right under VIN/PGND, smallest nearest VIN
        P(c % 4, bx + 1.9, 26.85, 90)
        P(c % 5, bx + 3.5, 26.85, 90)
        P(c % 6, bx + 0.08, 27.05, 90)
        P(r % 3, bx - 1.9, 26.85, 90)              # DNP snubber under SW
        P(c % 7, bx - 3.5, 26.85, 90)
        P(c % 9, bx - 2.35, 30.45, 0)             # 2 x 4.7 uF 1210 right behind the hot loop
        P('C%d10' % k, bx + 2.35, 30.45, 0)

    # protections column, x 0.6-8.6, y 8-26
    P('U701', 2.7, 9.9, 0); P('C703', 6.0, 9.9, 90)
    for ref, x in zip(('R701', 'C701', 'R702', 'R703', 'C702', 'R713', 'R704'), (1.2, 2.3, 3.4, 4.5, 5.6, 6.7, 7.8)):
        P(ref, x, 13.0, 90)
    P('U703', 3.9, 16.1, 0); P('C705', 7.8, 16.1, 90)
    for ref, x in zip(('R707', 'R708', 'R710', 'C706', 'R705'), (1.2, 2.3, 3.4, 4.5, 5.6)):
        P(ref, x, 19.1, 90)
    P('R709', 7.55, 19.7, 90)
    P('R714', 6.4, 22.4, 90); P('RT701', 8.9, 22.35, 0); P('C707', 7.45, 23.9, 0)
    P('TP701', 2.0, 24.6); P('R706', 4.0, 24.6, 90)

    # ADC and reference, south-west
    P('U620', 4.5, 29.6, 0)
    P('C623', 2.35, 33.55, 0); P('C624', 5.87, 33.55, 0)
    P('C625', 2.35, 35.65, 0); P('C626', 5.87, 35.65, 0)
    P('R621', 8.13, 33.5, 90); P('C621', 8.13, 35.55, 90)
    P('U621', 2.7, 38.6, 0); P('C627', 5.4, 37.7, 90)
    P('C622', 6.45, 37.72, 90); P('R622', 6.1, 39.7, 90)

    # phase shunts (inline, U and V) and their INA241s
    P('R601', 12.55, 34.2, 0); P('U601', 10.4, 38.4, 0); P('C601', 10.4, 41.2, 0)
    P('R611', 26.0, 34.2, 0); P('U611', 16.4, 39.5, 270); P('C611', 16.4, 43.6, 0)
    P('R623', 18.3, 33.4, 90); P('R624', 19.5, 33.4, 90)      # SDO series resistors

    # motor terminal: centred so pin 3 (W) sits straight under bridge W's SW pin
    P('J601', 21.42, 42.0, 0)

    # VBUS feed, east side
    P('H401', 43.2, 10.5); P('H402', 43.2, 17.0)
    P('D401', 42.3, 25.0, 90)
    P('C401', 40.65, 32.35, 90); P('C402', 44.0, 32.35, 90)
    P('C403', 40.65, 37.1, 90); P('C404', 44.0, 37.1, 90)
    P('C405', 38.35, 11.0, 90); P('C406', 37.3, 44.92, 0)
    P('R402', 36.98, 35.88, 90); P('U401', 37.1, 41.52, 0); P('C414', 39.95, 41.0, 90)

    # aux: LDO and LED, north-east corner
    P('U502', 38.6, 2.4, 90); P('C507', 37.4, 5.6, 90); P('C508', 38.5, 5.6, 90)
    P('R506', 39.6, 5.6, 90); P('D502', 37.4, 7.6, 90)

    # test points
    for ref, y in zip(('TP801', 'TP802', 'TP803', 'TP804'), (1.15, 3.35, 5.55, 7.75)):
        P(ref, 8.2, y)
    P('TP805', 7.9, 43.3); P('TP806', 10.05, 43.3); P('TP807', 12.2, 43.3); P('TP401', 9.0, 45.45)


# ---------------------------------------------------------------- board
def outline(board):
    r = 0.5
    x0, y0, x1, y1 = OX, OY, OX + W, OY + W
    def seg(a, b):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(VECTOR2I(FromMM(a[0]), FromMM(a[1]))); s.SetEnd(VECTOR2I(FromMM(b[0]), FromMM(b[1])))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(0.05)); board.Add(s)
    def arc(cx, cy, sx, sy, ex, ey):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_ARC)
        mx = cx + (sx + ex - 2 * cx) / 2 ** 0.5 / 2 * 2 ** 0.5 / 1.0
        # midpoint on the arc, 45 degrees between start and end
        dx, dy = (sx - cx) + (ex - cx), (sy - cy) + (ey - cy)
        L = (dx * dx + dy * dy) ** 0.5
        m = (cx + dx / L * r, cy + dy / L * r)
        s.SetArcGeometry(VECTOR2I(FromMM(sx), FromMM(sy)), VECTOR2I(FromMM(m[0]), FromMM(m[1])), VECTOR2I(FromMM(ex), FromMM(ey)))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(0.05)); board.Add(s)
    seg((x0 + r, y0), (x1 - r, y0)); seg((x1, y0 + r), (x1, y1 - r))
    seg((x1 - r, y1), (x0 + r, y1)); seg((x0, y1 - r), (x0, y0 + r))
    arc(x1 - r, y0 + r, x1 - r, y0, x1, y0 + r)
    arc(x1 - r, y1 - r, x1, y1 - r, x1 - r, y1)
    arc(x0 + r, y1 - r, x0 + r, y1, x0, y1 - r)
    arc(x0 + r, y0 + r, x0, y0 + r, x0 + r, y0)


def tidy_fab_text(fp):
    """One readable designator per part on F.Fab, sized to the part; values and duplicate refs hidden."""
    fp.Value().SetVisible(False)
    dup = [it for it in fp.GraphicalItems()
           if isinstance(it, pcbnew.PCB_TEXT) and it.GetText() in ('${REFERENCE}', '%R') and it.GetLayer() == pcbnew.F_Fab]
    for it in dup:
        fp.Remove(it)
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox()
    w, h = pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight())
    vertical = h > w * 1.3
    span = (h if vertical else w) * 0.8
    size = max(0.35, min(1.2, span / max(1, len(fp.GetReference())) / 0.9, (w if vertical else h) * 0.55))
    rf = fp.Reference()
    rf.SetPosition(fp.GetPosition())
    rf.SetTextAngleDegrees(90 if vertical else 0)
    rf.SetTextSize(VECTOR2I(FromMM(size), FromMM(size))); rf.SetTextThickness(FromMM(size * 0.15))


def build(dump=False):
    comps, nets = read_netlist()
    if dump:
        for ref in sorted(comps, key=lambda r: (r.rstrip('0123456789'), int(''.join(ch for ch in r if ch.isdigit()) or 0))):
            fp = load_fp(comps[ref]['fp'])
            bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else fp.GetBoundingBox()
            print('%-7s %-14s %-48s %5.2f x %5.2f' % (ref, comps[ref]['value'][:14], comps[ref]['fp'],
                  pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight())))
        return
    placement()
    board = pcbnew.CreateEmptyBoard()
    board.SetCopperLayerCount(4)
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(FromMM(1.6))
    # JLC 4-layer capabilities: 0.5 mm pitch parts need 0.15 mm gaps; LMG2100 thermal vias are 0.2 mm
    ds.m_NetSettings.GetDefaultNetclass().SetClearance(FromMM(0.15))
    ds.m_MinClearance = FromMM(0.15)
    ds.m_MinThroughDrill = FromMM(0.2)
    outline(board)

    netinfo = {}
    for name, _ in nets:
        ni = pcbnew.NETINFO_ITEM(board, name); board.Add(ni); netinfo[name] = ni
    padnet = {}
    for name, nodes in nets:
        for ref, pin in nodes:
            padnet[(ref, pin)] = name

    missing = []
    for ref, c in comps.items():
        fp = load_fp(c['fp'])
        fp.SetReference(ref); fp.SetValue(c['value'])
        fp.SetFPIDAsString(c['fp'])
        for k in ('LCSC', 'MPN'):
            if c['fields'].get(k):
                f = pcbnew.PCB_FIELD(fp, fp.GetNextFieldOrdinal() if hasattr(fp, 'GetNextFieldOrdinal') else 0, k)
                f.SetText(c['fields'][k]); f.SetVisible(False); f.SetLayer(pcbnew.F_Fab)
                fp.Add(f)
        # designators go on F.Fab for now (silk is laid out after routing)
        rf = fp.Reference(); rf.SetLayer(pcbnew.F_Fab); rf.SetPosition(fp.GetPosition())
        rf.SetTextSize(VECTOR2I(FromMM(0.5), FromMM(0.5))); rf.SetTextThickness(FromMM(0.08))
        fp.SetPath(pcbnew.KIID_PATH(c['path']))
        if c['dnp']: fp.SetDNP(True)
        if c['exclude_bom']: fp.SetExcludedFromBOM(True)
        for pad in fp.Pads():
            n = padnet.get((ref, pad.GetNumber()))
            if n: pad.SetNet(netinfo[n])
        board.Add(fp)
        if ref in PLACE:
            x, y, rot = PLACE[ref]
            fp.SetOrientationDegrees(rot)
            fp.SetPosition(VECTOR2I(FromMM(OX + x), FromMM(OY + y)))
            tidy_fab_text(fp)
        else:
            missing.append(ref)
            fp.SetPosition(VECTOR2I(FromMM(OX + W + 10), FromMM(OY + 5 + 3 * len(missing))))
    extra = sorted(set(PLACE) - set(comps))
    out = os.path.join(PRJ, 'power-board.kicad_pcb')
    board.Save(out)
    print('saved', out, '| parts', len(comps), '| not placed:', missing, '| unknown refs in PLACE:', extra)


if __name__ == '__main__':
    build(dump='--dump' in sys.argv)
