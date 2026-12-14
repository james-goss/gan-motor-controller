"""Minimal KiCad schematic writer: place library symbols, draw real wires.

Coordinates are in mm, y down, and should sit on the 1.27 mm grid.
Pin positions come from the library, so wires land exactly on pins.
"""
import uuid, os
from sexp import load, xform

KICAD_SYM = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols'
PROJECT = 'power-board'
LOCAL_LIBS = {}   # lib nickname -> path, filled by the caller

def U():
    return str(uuid.uuid4())

def q(s):
    return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"') + '"'

def libpath(lib):
    return LOCAL_LIBS.get(lib) or os.path.join(KICAD_SYM, lib + '.kicad_sym')

def eff(size=1.27, hide=False, justify=None, bold=False):
    s = '(effects (font (size %s %s)%s)' % (size, size, ' (bold yes)' if bold else '')
    if justify: s += ' (justify %s)' % justify
    if hide: s += ' (hide yes)'
    return s + ')'

class Placed:
    def __init__(self, sheet, lib_id, ref, at, rot, unit, mirror):
        self.sheet, self.lib_id, self.ref, self.at, self.rot, self.unit, self.mirror = sheet, lib_id, ref, at, rot, unit, mirror
        self.ls = sheet.libsym(lib_id)
    def pin(self, key):
        """Pin connection point by number or name (this unit or common unit 0)."""
        for p in self.ls.pins:
            if p['unit'] in (0, self.unit) and (p.get('num') == str(key) or p.get('name') == str(key)):
                return xform(p['x'], p['y'], self.at[0], self.at[1], self.rot, self.mirror)
        raise KeyError('%s has no pin %s' % (self.ref, key))

class Sheet:
    def __init__(self, title, paper='A4', rev='A', date='2026-12-13', comments=(), dy=0, dx=0):
        self.dy, self.dx = dy, dx
        self.title, self.paper, self.rev, self.date, self.comments = title, paper, rev, date, comments
        self.uuid = U()
        self.libs = {}
        self.body = []
        self.symbols = []   # (placed, text-builder)

    def libsym(self, lib_id):
        if lib_id not in self.libs:
            lib, name = lib_id.split(':')
            self.libs[lib_id] = load(libpath(lib), lib, name)
        return self.libs[lib_id]

    # ---------- symbols ----------
    def place(self, lib_id, ref, value, at, rot=0, unit=1, mirror=False, fp='', lcsc='', mpn='',
              fields=None, refpos=None, valpos=None, hide_ref=False, hide_val=False,
              in_bom=True, dnp=False, on_board=True, show=(), justify=None):
        p = Placed(self, lib_id, ref, at, rot, unit, mirror)
        ls = p.ls
        x, y = at
        vert = rot in (0, 180)
        if ls.power:
            hide_ref = True
        if refpos is None or valpos is None:
            if ls.power:
                # value text beyond the symbol body, along the pin direction
                d = {0: (0, -3.81), 180: (0, 3.81), 90: (-3.81, 0), 270: (3.81, 0)}[rot]
                if lib_id.endswith(('GND', 'GNDPWR')): d = (-d[0], -d[1])
                rp, vp = (x, y), (x + d[0], y + d[1])
            elif vert:
                rp, vp = (x + 2.54, y - 1.27), (x + 2.54, y + 1.27)
            else:
                rp, vp = (x, y - 3.175), (x, y + 3.175)
            refpos = refpos or rp; valpos = valpos or vp
        just = justify or ('left' if (vert and not ls.power and refpos[0] > x) else None)
        if rot in (90, 270) and just in ('left', 'right'):
            just = {'left': 'right', 'right': 'left'}[just]   # KiCad mirrors justification on rotated symbols
        props = [('Reference', ref, refpos, hide_ref, just), ('Value', value, valpos, hide_val, just),
                 ('Footprint', fp, at, True, None), ('Datasheet', ls.props.get('Datasheet', ''), at, True, None),
                 ('Description', ls.props.get('Description', ''), at, True, None)]
        extra = dict(fields or {})
        if lcsc: extra['LCSC'] = lcsc
        if mpn: extra['MPN'] = mpn
        for k, v in extra.items():
            props.append((k, v, at, k not in show, None))
        pins = sorted({pp['num'] for pp in ls.pins if pp['unit'] in (0, unit)})
        self.symbols.append((p, props, pins, in_bom, dnp, on_board))
        return p

    def power(self, name, at, rot=0, lib='power'):
        n = getattr(self, '_pwr', 0) + 1; self._pwr = n
        return self.place('%s:%s' % (lib, name), '#PWR%03d' % n, name, at, rot)

    def flag(self, at, rot=0, valpos=None, hide_val=False):
        n = getattr(self, '_flg', 0) + 1; self._flg = n
        if valpos is None:
            valpos = (at[0], at[1] + (3.81 if rot == 180 else -3.81))
        return self.place('power:PWR_FLAG', '#FLG%03d' % n, 'PWR_FLAG', at, rot, valpos=valpos, hide_val=hide_val)

    # ---------- drawing ----------
    def wire(self, *pts):
        for a, b in zip(pts, pts[1:]):
            if a != b:
                self.body.append('(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid %s))' % (a[0], a[1], b[0], b[1], q(U())))

    def bus(self, *pts):
        for a, b in zip(pts, pts[1:]):
            if a != b:
                self.body.append('(bus (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid %s))' % (a[0], a[1], b[0], b[1], q(U())))

    def bus_entry(self, at, size=(2.54, 2.54)):
        """Entry from bus point 'at' to wire point at + size."""
        self.body.append('(bus_entry (at %s %s) (size %s %s) (stroke (width 0) (type default)) (uuid %s))' % (at[0], at[1], size[0], size[1], q(U())))

    def junction(self, pt):
        self.body.append('(junction (at %s %s) (diameter 0) (color 0 0 0 0) (uuid %s))' % (pt[0], pt[1], q(U())))

    def noconn(self, pt):
        self.body.append('(no_connect (at %s %s) (uuid %s))' % (pt[0], pt[1], q(U())))

    def label(self, name, pt, rot=0):
        j = 'left bottom' if rot in (0, 90) else 'right bottom'
        self.body.append('(label %s (at %s %s %s) (fields_autoplaced yes) %s (uuid %s))' % (q(name), pt[0], pt[1], rot, eff(justify=j), q(U())))

    def hlabel(self, name, pt, shape='input', rot=180):
        """rot 180: label sits left of pt (wire goes right). rot 0: label right of pt."""
        j = 'right' if rot == 180 else 'left'
        self.body.append('(hierarchical_label %s (shape %s) (at %s %s %s) (fields_autoplaced yes) %s (uuid %s))' % (q(name), shape, pt[0], pt[1], rot, eff(justify=j), q(U())))

    def text(self, s, pt, size=1.27, bold=False, justify='left bottom'):
        self.body.append('(text %s (exclude_from_sim no) (at %s %s 0) %s (uuid %s))' % (q(s), pt[0], pt[1], eff(size, justify=justify, bold=bold), q(U())))

    def box(self, x1, y1, x2, y2, title=None):
        """Dashed outline around a functional block."""
        self.body.append('(rectangle (start %s %s) (end %s %s) (stroke (width 0) (type dash)) (fill (type none)) (uuid %s))' % (x1, y1, x2, y2, q(U())))
        if title:
            self.text(title, (x1 + 1.27, y1 + 3.81), 1.524, bold=True)

    def sheet(self, file, name, at, size, pins, page, fill=None):
        """Hierarchical sheet symbol. pins: list of (name, shape, side, offset)."""
        x, y = at; w, h = size
        su = U()
        s = ['(sheet (at %s %s) (size %s %s) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (fields_autoplaced yes)' % (x, y, w, h),
             '(stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000)) (uuid %s)' % q(su),
             '(property "Sheetname" %s (at %s %s 0) %s)' % (q(name), x, y - 0.7116, eff(justify='left bottom')),
             '(property "Sheetfile" %s (at %s %s 0) %s)' % (q(file), x, y + h + 0.5846, eff(justify='left top', hide=True))]
        locs = {}
        for pn, shape, side, off in pins:
            if side == 'left': px, py, r, j = x, y + off, 180, 'left'
            else: px, py, r, j = x + w, y + off, 0, 'right'
            s.append('(pin %s %s (at %s %s %s) (uuid %s) %s)' % (q(pn), shape, px, py, r, q(U()), eff(justify=j)))
            locs[pn] = (px, py)
        s.append('(instances (project %s (path "/%s" (page %s))))' % (q(PROJECT), self.uuid, q(page)))
        s.append(')')
        self.body.append('\n'.join(s))
        return su, locs

    # ---------- output ----------
    def write(self, path, inst_paths):
        """inst_paths: list of (path string, ref_fn) for each place this sheet is used."""
        out = ['(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0")',
               '(uuid %s)' % q(self.uuid), '(paper %s)' % q(self.paper),
               '(title_block (title %s) (date %s) (rev %s) (company "gan-motor-controller")' % (q(self.title), q(self.date), q(self.rev))]
        for i, c in enumerate(self.comments, 1):
            out.append('(comment %d %s)' % (i, q(c)))
        out.append(')')
        out.append('(lib_symbols')
        for ls in self.libs.values():
            out.append(ls.cache_text())
        out.append(')')
        objs = list(self.body)
        for p, props, pins, in_bom, dnp, on_board in self.symbols:
            x, y = p.at
            s = ['(symbol (lib_id %s) (at %s %s %s)%s (unit %d) (exclude_from_sim no) (in_bom %s) (on_board %s) (dnp %s) (uuid %s)' % (
                q(p.lib_id), x, y, p.rot, ' (mirror x)' if p.mirror else '', p.unit,
                'yes' if in_bom else 'no', 'yes' if on_board else 'no', 'yes' if dnp else 'no', q(getattr(p, 'uuid', None) or U()))]
            for k, v, pos, hide, just in props:
                s.append('(property %s %s (at %s %s %s) %s)' % (q(k), q(v), pos[0], pos[1], p.rot if p.rot in (90, 270) else 0, eff(hide=hide, justify=just)))
            for n in pins:
                s.append('(pin %s (uuid %s))' % (q(n), q(U())))
            s.append('(instances (project %s' % q(PROJECT))
            for ip, fn in inst_paths:
                s.append('(path %s (reference %s) (unit %d))' % (q(ip), q(fn(p.ref)), p.unit))
            s.append(')))')
            objs.append('\n'.join(s))
        if self.dy or self.dx:
            import re
            sh = lambda m: '(%s %s %s' % (m.group(1), round(float(m.group(2)) + self.dx, 4), round(float(m.group(3)) + self.dy, 4))
            objs = [re.sub(r'\((at|xy|start|end) (-?[\d.]+) (-?[\d.]+)', sh, o) for o in objs]
        out += objs
        if inst_paths and inst_paths[0][0] == '/' + self.uuid:
            out.append('(sheet_instances (path "/" (page "1")))')
        out.append('(embedded_fonts no))')
        open(path, 'w').write('\n'.join(out) + '\n')
