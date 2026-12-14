"""Fit study: build hardware/fit-study/fit-study.kicad_pcb from placement.json.

Run with KiCad's bundled Python (it has the pcbnew module), from the repo root:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 scripts/fitstudy/build_kicad.py

What it makes: a 45 mm round, 6-layer, 1.6 mm board with every part from placement.json
on its side (F = top, B = bottom, FB = through-hole, placed on top). No schematic, no nets,
no tracks. Thermal patches go on B.Cu, the encoder keep-out is a rule area on the bottom.
Parts whose footprint is not in the KiCad libraries get a plain box (courtyard + fab outline)
of the size in placement.json, and are listed at the end so they can be fixed.

Coordinates in placement.json are mm from the board centre, y down (KiCad's way),
rotation in degrees, counter-clockwise as seen from the top.
"""
import json, os, sys
import pcbnew
from pcbnew import FromMM, VECTOR2I

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT_DIR = os.path.join(REPO, 'hardware', 'fit-study')
KICAD = '/Applications/KiCad/KiCad.app/Contents'
STOCK_FP = KICAD + '/SharedSupport/footprints'
LIBS = {'gan_power': os.path.join(REPO, 'hardware', 'power-board', 'lib', 'gan_power.pretty')}

CX, CY, R = 100.0, 100.0, 22.5      # board centre on the KiCad sheet, radius (mm)


def P(x, y):
    return VECTOR2I(FromMM(CX + x), FromMM(CY + y))


def load_fp(libid):
    if not libid:
        return None
    lib, name = libid.split(':')
    path = LIBS.get(lib) or os.path.join(STOCK_FP, lib + '.pretty')
    try:
        return pcbnew.FootprintLoad(path, name)
    except Exception:
        return None


def box_fp(board, p):
    """Stand-in footprint: courtyard and fab rectangle of the model size, centred on the origin."""
    fp = pcbnew.FOOTPRINT(board)
    w, h = p['cw'] / 2, p['ch'] / 2
    for layer, inset in ((pcbnew.F_CrtYd, 0.0), (pcbnew.F_Fab, 0.25)):
        s = pcbnew.PCB_SHAPE(fp, pcbnew.SHAPE_T_RECT)
        s.SetStart(VECTOR2I(FromMM(-w + inset), FromMM(-h + inset)))
        s.SetEnd(VECTOR2I(FromMM(w - inset), FromMM(h - inset)))
        s.SetLayer(layer); s.SetWidth(FromMM(0.05 if layer == pcbnew.F_CrtYd else 0.1))
        fp.Add(s)
    return fp


def flip(fp):
    pos = fp.GetPosition()
    try:
        fp.Flip(pos, pcbnew.FLIP_DIRECTION_TOP_BOTTOM)      # KiCad 9+
    except Exception:
        fp.Flip(pos, False)


def outline(board):
    s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_CIRCLE)
    s.SetCenter(P(0, 0)); s.SetEnd(P(R, 0))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(0.05))
    board.Add(s)


def polygon_outline(pts):
    o = pcbnew.SHAPE_LINE_CHAIN()
    for x, y in pts:
        o.Append(FromMM(CX + x), FromMM(CY + y))
    o.SetClosed(True)
    return o


def zones(board, zs):
    for z in zs:
        if z['kind'] == 'copper':
            zone = pcbnew.ZONE(board)
            zone.SetLayer(pcbnew.B_Cu)
            zone.Outline().AddOutline(polygon_outline(z['pts']))
            zone.SetZoneName(z['name'])
            zone.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
            board.Add(zone)
        elif z['kind'] == 'keepout_footprints':
            cx, cy, r = z['circle']
            import math
            pts = [(cx + r * math.cos(2 * math.pi * i / 48), cy + r * math.sin(2 * math.pi * i / 48)) for i in range(48)]
            zone = pcbnew.ZONE(board)
            zone.SetIsRuleArea(True)
            zone.SetLayer(pcbnew.B_Cu)
            zone.Outline().AddOutline(polygon_outline(pts))
            zone.SetZoneName(z['name'])
            zone.SetDoNotAllowFootprints(True)
            zone.SetDoNotAllowTracks(False); zone.SetDoNotAllowVias(False)
            zone.SetDoNotAllowPads(False); zone.SetDoNotAllowCopperPour(False)
            board.Add(zone)


def label(fp, ref):
    fp.Value().SetVisible(False)
    rf = fp.Reference()
    rf.SetLayer(pcbnew.B_Fab if fp.IsFlipped() else pcbnew.F_Fab)
    rf.SetPosition(fp.GetPosition())
    rf.SetTextSize(VECTOR2I(FromMM(0.5), FromMM(0.5))); rf.SetTextThickness(FromMM(0.08))


def build():
    parts = json.load(open(os.path.join(OUT_DIR, 'placement.json')))
    zs = json.load(open(os.path.join(OUT_DIR, 'zones.json')))
    board = pcbnew.CreateEmptyBoard()
    board.SetCopperLayerCount(6)
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(FromMM(1.6))
    ds.m_NetSettings.GetDefaultNetclass().SetClearance(FromMM(0.1))
    ds.m_MinClearance = FromMM(0.1)
    outline(board)

    boxed, report = [], []
    for p in parts:
        ref = p['ref']
        if ref.startswith('KO'):
            continue                                   # model-only keep-outs; the real USB-C footprint has its pegs
        fp = load_fp(p.get('fp'))
        if fp is None:
            fp = box_fp(board, p)
            boxed.append('%s (%s)' % (ref, p.get('fp')))
        fp.SetReference(ref); fp.SetValue(p.get('value', ''))
        board.Add(fp)
        fp.SetPosition(P(p['x'], p['y']))
        if p['side'] == 'B':
            flip(fp)
        fp.SetOrientationDegrees(p['rot'] % 360)
        label(fp, ref)
        side = 'B' if fp.IsFlipped() else 'F'
        cy = fp.GetCourtyard(pcbnew.B_CrtYd if side == 'B' else pcbnew.F_CrtYd)
        bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox()
        report.append(dict(ref=ref, side=side, model=[p['cw'], p['ch']],
                           kicad_bbox=[round(pcbnew.ToMM(bb.GetWidth()), 2), round(pcbnew.ToMM(bb.GetHeight()), 2)]))
    zones(board, zs)
    out = os.path.join(OUT_DIR, 'fit-study.kicad_pcb')
    board.Save(out)
    json.dump(dict(boxed=boxed, parts=report), open(os.path.join(OUT_DIR, 'build-report.json'), 'w'), indent=1)
    print('saved', out)
    print('parts', len(report), '| box stand-ins:', len(boxed))
    for b in boxed:
        print('  box:', b)


if __name__ == '__main__':
    build()
