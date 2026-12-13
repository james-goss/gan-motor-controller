#!/usr/bin/env python3
"""Generate the power board's project footprints and simple 3D models.

Writes hardware/power-board/lib/gan_power.pretty/*.kicad_mod and
hardware/power-board/lib/gan_power.3dshapes/*.wrl.

Footprints made here:
  TI_VQFN-17_RAR0017B          LMG2100R044, from TI drawing 4229681/B (datasheet p.27)
  L_Sunltech_SLO0630H          SLO0630H330MTT (LCSC C207844), Sunltech land pattern
  TI_SO-PowerPAD-8_ThermalVias KiCad stock copy, model path fixed (stock path is broken)
  AMASS_XT60PW-M_...           KiCad stock copy, pointed at a local model (KiCad ships none)

Models are plain box VRML: right size and pin positions, not photo-real.
Units: mm, KiCad footprint axes (x right, y down). VRML is written in 0.1 inch.
"""
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LIB = os.path.join(ROOT, 'hardware', 'power-board', 'lib')
PRETTY = os.path.join(LIB, 'gan_power.pretty')
SHAPES = os.path.join(LIB, 'gan_power.3dshapes')
STOCK = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints'
MODEL_LOCAL = '${KIPRJMOD}/lib/gan_power.3dshapes/'


def f(v):
    s = f'{v:.4f}'.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


# ---------------------------------------------------------------- footprint text
def line(x1, y1, x2, y2, layer, w):
    return (f'\t(fp_line (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)})\n'
            f'\t\t(stroke (width {f(w)}) (type solid)) (layer "{layer}"))\n')


def rect(x1, y1, x2, y2, layer, w):
    return (f'\t(fp_rect (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)})\n'
            f'\t\t(stroke (width {f(w)}) (type solid)) (fill no) (layer "{layer}"))\n')


def poly(pts, layer, w):
    p = ' '.join(f'(xy {f(x)} {f(y)})' for x, y in pts)
    return (f'\t(fp_poly (pts {p})\n'
            f'\t\t(stroke (width {f(w)}) (type solid)) (fill no) (layer "{layer}"))\n')


def circle(x, y, r, layer, w, fill='no'):
    return (f'\t(fp_circle (center {f(x)} {f(y)}) (end {f(x + r)} {f(y)})\n'
            f'\t\t(stroke (width {f(w)}) (type solid)) (fill {fill}) (layer "{layer}"))\n')


def text(kind, value, x, y, layer, hide=False):
    h = ' (hide yes)' if hide else ''
    return (f'\t(property "{kind}" "{value}" (at {f(x)} {f(y)} 0) (layer "{layer}"){h}\n'
            f'\t\t(effects (font (size 1 1) (thickness 0.15))))\n')


def smd_rect(num, x1, y1, x2, y2, extra=''):
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    return (f'\t(pad "{num}" smd roundrect (at {f(cx)} {f(cy)}) (size {f(abs(x2 - x1))} {f(abs(y2 - y1))})\n'
            f'\t\t(layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.1){extra})\n')


def smd_custom(num, rects, paste_margin=None):
    """Custom pad from a union of rectangles (x1, y1, x2, y2) in footprint coords.
    The anchor sits in the middle of the first rectangle."""
    x1, y1, x2, y2 = rects[0]
    ax, ay = (x1 + x2) / 2, (y1 + y2) / 2
    prims = ''
    for (a, b, c, d) in rects:
        pts = [(a - ax, b - ay), (c - ax, b - ay), (c - ax, d - ay), (a - ax, d - ay)]
        p = ' '.join(f'(xy {f(x)} {f(y)})' for x, y in pts)
        prims += f'\t\t\t(gr_poly (pts {p}) (width 0) (fill yes))\n'
    pm = f'\n\t\t(solder_paste_margin {f(paste_margin)})' if paste_margin is not None else ''
    return (f'\t(pad "{num}" smd custom (at {f(ax)} {f(ay)}) (size 0.2 0.2)\n'
            f'\t\t(layers "F.Cu" "F.Paste" "F.Mask"){pm}\n'
            f'\t\t(options (clearance outline) (anchor rect))\n'
            f'\t\t(primitives\n{prims}\t\t))\n')


def via_pad(num, x, y, drill=0.2, size=0.4):
    return (f'\t(pad "{num}" thru_hole circle (at {f(x)} {f(y)}) (size {f(size)} {f(size)}) (drill {f(drill)})\n'
            f'\t\t(layers "*.Cu") (remove_unused_layers no) (zone_connect 2))\n')


def model(path, offset=(0, 0, 0), rot=(0, 0, 0)):
    return (f'\t(model "{path}"\n'
            f'\t\t(offset (xyz {f(offset[0])} {f(offset[1])} {f(offset[2])}))\n'
            f'\t\t(scale (xyz 1 1 1))\n'
            f'\t\t(rotate (xyz {f(rot[0])} {f(rot[1])} {f(rot[2])})))\n')


def footprint(name, descr, tags, body, attr='smd', ref_y=-4, val_y=4):
    return (f'(footprint "{name}"\n'
            f'\t(version 20260206)\n\t(generator "gan_fpgen")\n\t(generator_version "1.0")\n'
            f'\t(layer "F.Cu")\n'
            f'\t(descr "{descr}")\n\t(tags "{tags}")\n'
            + text('Reference', 'REF**', 0, ref_y, 'F.SilkS')
            + text('Value', name, 0, val_y, 'F.Fab')
            + f'\t(attr {attr})\n'
            + body + ')\n')


# ---------------------------------------------------------------- VRML
class Wrl:
    COLORS = {
        'black': (0.10, 0.10, 0.10, 0.3),
        'grey': (0.30, 0.28, 0.27, 0.2),
        'metal': (0.80, 0.80, 0.82, 0.8),
        'gold': (0.85, 0.65, 0.20, 0.8),
        'yellow': (0.95, 0.80, 0.10, 0.3),
    }

    def __init__(self):
        self.shapes = []

    def box(self, x1, y1, x2, y2, z1, z2, color):
        self.shapes.append((min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2), z1, z2, color))

    def write(self, path):
        out = ['#VRML V2.0 utf8\n# Simple box model generated by scripts/fpgen/gen_footprints.py\n']
        for (x1, y1, x2, y2, z1, z2, c) in self.shapes:
            r, g, b, s = self.COLORS[c]
            # VRML axes: X right, Y = -footprint y, Z up. Units 0.1 inch.
            k = 1 / 2.54
            xs, ys, zs = (x1 * k, x2 * k), (-y2 * k, -y1 * k), (z1 * k, z2 * k)
            pts = [(xs[i], ys[j], zs[m]) for m in (0, 1) for j in (0, 1) for i in (0, 1)]
            faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
            out.append('Shape {\n appearance Appearance { material Material {\n'
                       f'  diffuseColor {r:.3f} {g:.3f} {b:.3f} specularColor {s:.2f} {s:.2f} {s:.2f} shininess {s:.2f} }} }}\n'
                       ' geometry IndexedFaceSet { solid FALSE\n  coord Coordinate { point [\n'
                       + ',\n'.join(f'   {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}' for p in pts)
                       + ' ] }\n  coordIndex [ '
                       + ', '.join(' '.join(str(i) for i in fc) + ' -1' for fc in faces)
                       + ' ] }\n}\n')
        with open(path, 'w') as fh:
            fh.write(''.join(out))


# ---------------------------------------------------------------- LMG2100 (RAR0017B)
def lmg2100():
    """TI RAR0017B land pattern (LMG2100R044 datasheet SNOSDF9B p.27), metal as drawn.
    Datasheet y points up; KiCad y points down, so every y is negated."""
    def r(x1, x2, y1, y2):  # datasheet coords -> KiCad rect
        return (x1, -y2, x2, -y1)

    pads = {}
    # Corner L-shaped pins 1 and 11
    pads['1'] = [r(-2.0, -1.75, 2.2, 2.95), r(-2.45, -1.75, 2.2, 2.45)]
    pads['11'] = [r(1.75, 2.0, 2.2, 2.95), r(1.75, 2.45, 2.2, 2.45)]
    # Side pins: 0.7 x 0.25
    for n, y in (('2', 1.825), ('3', 1.325), ('4', 0.825)):
        pads[n] = [r(-2.45, -1.75, y - 0.125, y + 0.125)]
    for n, y in (('10', 1.825), ('9', 1.325), ('8', 0.825)):
        pads[n] = [r(1.75, 2.45, y - 0.125, y + 0.125)]
    # Top row pins: 0.25 x 0.7
    for n, x in (('16', -1.175), ('15', -0.675), ('14', -0.175), ('13', 0.325), ('12', 0.825)):
        pads[n] = [r(x - 0.125, x + 0.125, 2.25, 2.95)]
    # Power pads
    pads['17'] = [r(-1.4, 0.95, 0.685, 1.9), r(-0.95, 0.95, 0.571, 0.685)]
    pads['6'] = [r(-0.95, 0.95, -2.625, 0.271)] + [r(x - 0.125, x + 0.125, -2.95, -2.625)
                                                  for x in (-0.675, -0.175, 0.325)]
    pads['5'] = [r(-2.125, -1.75, -2.6, -0.1)] + [r(-2.45, -2.125, a, b) for a, b in
                                                ((-0.462, -0.1), (-0.962, -0.712), (-1.462, -1.212), (-1.962, -1.712))]
    pads['7'] = [r(1.75, 2.125, -2.6, -0.1)] + [r(2.125, 2.45, a, b) for a, b in
                                              ((-0.712, -0.462), (-1.212, -0.962), (-1.712, -1.462), (-2.212, -1.962))]

    big = {'5', '6', '7', '17'}
    body = ''
    for n in ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13', '14', '15', '16', '17']:
        rects = pads[n]
        if len(rects) == 1 and n not in big:
            body += smd_rect(n, *rects[0])
        else:
            body += smd_custom(n, rects, paste_margin=-0.05 if n in big else None)
    # Optional thermal vias from the TI drawing (0.2 mm drill), tented on the back
    for x in (-0.75, 0, 0.75):
        for y in (1.7, 0.771):
            body += via_pad('17', x, -y)
        for y in (-0.177, -1.177, -2.177):
            body += via_pad('6', x, -y)

    hx, hy = 2.25, 2.75
    body += poly([(-hx + 0.5, -hy), (hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy + 0.5)], 'F.Fab', 0.1)
    # Silk: corner ticks clear of the pads, pin 1 dot
    s = 0.12
    sx, sy = hx + 0.11, hy + 0.11
    ty = 3.1  # top row pads reach y = -2.95, so the top ticks sit above them
    body += line(-2.2, -ty, -1.45, -ty, 'F.SilkS', s)
    body += line(sx, -ty, 1.0, -ty, 'F.SilkS', s)
    body += line(-sx, sy, -1.0, sy, 'F.SilkS', s)
    body += line(sx, sy, 1.0, sy, 'F.SilkS', s)
    body += circle(-2.6, -3.1, 0.12, 'F.SilkS', 0.12, fill='yes')
    body += rect(-2.75, -3.25, 2.75, 3.25, 'F.CrtYd', 0.05)
    body += ('\t(fp_text user "${REFERENCE}" (at 0 0 0) (layer "F.Fab")\n'
             '\t\t(effects (font (size 0.8 0.8) (thickness 0.12))))\n')
    body += model(MODEL_LOCAL + 'TI_VQFN-17_RAR0017B.wrl')
    open(os.path.join(PRETTY, 'TI_VQFN-17_RAR0017B.kicad_mod'), 'w').write(footprint(
        'TI_VQFN-17_RAR0017B',
        'TI RAR0017B VQFN-FCRLF-17 4.5x5.5 mm (LMG2100R044), land pattern from TI drawing 4229681/B, https://www.ti.com/lit/ds/symlink/lmg2100r044.pdf',
        'VQFN FCRLF RAR0017B LMG2100', body, ref_y=-4.1, val_y=4.1))

    w = Wrl()
    w.box(-hx, -hy, hx, hy, 0.03, 0.85, 'black')
    for rects in pads.values():
        for (x1, y1, x2, y2) in rects:
            # clip to the body outline
            w.box(max(x1, -hx), max(y1, -hy), min(x2, hx), min(y2, hy), 0, 0.05, 'metal')
    w.box(-hx + 0.25, -hy + 0.25, -hx + 0.55, -hy + 0.55, 0.85, 0.86, 'metal')  # pin 1 mark
    w.write(os.path.join(SHAPES, 'TI_VQFN-17_RAR0017B.wrl'))


# ---------------------------------------------------------------- Sunltech SLO0630H
def slo0630h():
    """Sunltech SLO0630H: body 7.1 x 6.6 x 3.0 max. Land G 7.5 outer, H 3.6 gap, I 3.0 tall."""
    G, H, I = 7.5, 3.6, 3.0
    body = smd_rect('1', -G / 2, -I / 2, -H / 2, I / 2) + smd_rect('2', H / 2, -I / 2, G / 2, I / 2)
    ax, by = 3.55, 3.3
    body += rect(-ax, -by, ax, by, 'F.Fab', 0.1)
    body += line(-ax - 0.11, -by - 0.11, ax + 0.11, -by - 0.11, 'F.SilkS', 0.12)
    body += line(-ax - 0.11, by + 0.11, ax + 0.11, by + 0.11, 'F.SilkS', 0.12)
    body += rect(-4.0, -3.65, 4.0, 3.65, 'F.CrtYd', 0.05)
    body += model(MODEL_LOCAL + 'L_Sunltech_SLO0630H.wrl')
    open(os.path.join(PRETTY, 'L_Sunltech_SLO0630H.kicad_mod'), 'w').write(footprint(
        'L_Sunltech_SLO0630H',
        'Sunltech SLO0630H molded power inductor 7.1x6.6x3.0 mm (LCSC C207844), land pattern from Sunltech datasheet Rev.03',
        'inductor SLO0630H', body, ref_y=-4.6, val_y=4.6))
    w = Wrl()
    w.box(-ax, -by, ax, by, 0.05, 3.0, 'grey')
    for sgn in (-1, 1):  # terminals: E 1.6 wide, D 2.8 deep, wrap up the end face
        w.box(sgn * (ax - 1.6), -1.4, sgn * ax, 1.4, 0, 0.05, 'metal')
        w.box(sgn * ax, -1.4, sgn * (ax + 0.05), 1.4, 0, 1.0, 'metal')
    w.write(os.path.join(SHAPES, 'L_Sunltech_SLO0630H.wrl'))


# ---------------------------------------------------------------- stock copies
def stock_copy(lib, name, new_model):
    t = open(os.path.join(STOCK, lib + '.pretty', name + '.kicad_mod')).read()
    t, n = re.subn(r'\(model "[^"]*"', f'(model "{new_model}"', t, count=1)
    assert n == 1, name
    open(os.path.join(PRETTY, name + '.kicad_mod'), 'w').write(t)


def xt60pw_model():
    """AMASS XT60PW-M, horizontal. Housing sizes taken from the KiCad footprint's F.Fab
    outline; 8.1 mm tall (XT60 face is 15.5 x 8.1). Pins 7.2 mm apart."""
    w = Wrl()
    w.box(-4.15, -16.35, 11.35, -2.15, 0, 8.1, 'yellow')
    w.box(-0.15, -2.15, 7.35, 1.85, 0, 8.1, 'yellow')
    for x in (0, 7.2):
        w.box(x - 0.75, -0.75, x + 0.75, 0.75, -3.5, 0.5, 'gold')
    for x in (-3.15, 10.35):  # plastic pegs
        w.box(x - 0.3, -6.85, x + 0.3, -5.15, -3.0, 0.5, 'yellow')
    w.write(os.path.join(SHAPES, 'AMASS_XT60PW-M_1x02_P7.20mm_Horizontal.wrl'))


def main():
    os.makedirs(PRETTY, exist_ok=True)
    os.makedirs(SHAPES, exist_ok=True)
    lmg2100()
    slo0630h()
    stock_copy('Package_SO', 'TI_SO-PowerPAD-8_ThermalVias',
               '${KICAD10_3DMODEL_DIR}/Package_SO.3dshapes/TI_SO-PowerPAD-8.step')
    stock_copy('Connector_AMASS', 'AMASS_XT60PW-M_1x02_P7.20mm_Horizontal',
               MODEL_LOCAL + 'AMASS_XT60PW-M_1x02_P7.20mm_Horizontal.wrl')
    xt60pw_model()
    print('wrote', sorted(os.listdir(PRETTY)), sorted(os.listdir(SHAPES)))


if __name__ == '__main__':
    main()
