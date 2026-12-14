"""Shared helpers for the Rev F schematic generator."""
import os, re, sys, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import sch
from sch import Sheet

G = 2.54
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
REVF = os.path.join(REPO, 'hardware', 'rev-f')

# deterministic UUIDs so re-running gives a stable diff
_NS = uuid.UUID('6b1c7b52-5a0e-4c41-9d8e-2f1f9b3c7a10')
_ctr = [0]
def U():
    _ctr[0] += 1
    return str(uuid.uuid5(_NS, 'revf-%d' % _ctr[0]))
sch.U = U

# which library symbol each reference uses
def symbol_for(ref, value):
    if re.match(r'^(R\d|JP)', ref): return 'R'
    if re.match(r'^RT', ref): return 'Thermistor_NTC'
    if re.match(r'^C\d', ref): return 'C'
    if re.match(r'^L\d', ref): return 'L'
    if re.match(r'^D1[0-4]$', ref): return 'LED'
    if ref == 'D1': return 'D_TVS'
    if ref == 'D5': return 'D_Schottky'
    if re.match(r'^H\d', ref): return 'MountingHole_Pad'
    if ref == 'Y1': return 'Oscillator_4pin'
    if ref == 'Y2': return 'Crystal_GND24'
    if ref == 'J3': return 'USB_C_Receptacle'
    if ref == 'J1': return 'XT30_Male'
    if ref == 'J4': return 'Conn_PH_3'
    if ref == 'J7': return 'TC2030'
    if ref in ('J101', 'J201', 'J301'): return 'PhasePad'
    if ref == 'U10': return 'XC7S25-1CSGA225I'
    fixed = {'U40': 'LMR16006Y', 'U41': 'MAX40200', 'U50': 'MAX40200', 'U42': 'TPS562242', 'U43': 'TPS562242',
             'U44': 'TPS7A2018', 'U20': 'ADS7853', 'U21': 'REF3030', 'U30': 'AS5047P', 'U5': 'INA293A2',
             'U4': 'TLV3201', 'U6': 'SN74LVC1G74', 'U7': 'SN74LVC1G08', 'U49': 'ADS1115',
             'U48': 'TCAN1044AVDRBRQ1', 'U46': 'CH347F', 'U47': 'USBLC6-2SC6', 'U45': 'W25Q64JV'}
    if ref in fixed: return fixed[ref]
    if re.match(r'^U[123]01$', ref): return value          # LMG2100R026 / R044
    if re.match(r'^U[123]02$', ref): return 'SN74LVC2G08'
    if re.match(r'^U[12]03$', ref): return 'INA241A3'
    raise KeyError(ref)


class Design:
    """Old design data for one variant: values, footprints, DNP, symbol UUIDs."""
    def __init__(self, variant, basedir):
        from netparse import load
        self.variant = variant
        self.comps, self.nets = load(os.path.join(basedir, variant + '.net'))
        d = os.path.join(basedir, 'old' + variant)
        self.uuid, self.dnp = {}, set()
        for f in os.listdir(d):
            if f.endswith('.kicad_sch'):
                t = open(os.path.join(d, f)).read()
                for m in re.finditer(r'\(lib_id "RevF:F_(\w+)"\)\(at [^)]*\)\(unit \d+\)\(in_bom \w+\)\(on_board \w+\)\(dnp (\w+)\)\(uuid "([^"]+)"', t):
                    self.uuid[m.group(1)] = m.group(3)
                    if m.group(2) == 'yes':
                        self.dnp.add(m.group(1))


class S(Sheet):
    """Sheet with part placement by reference, wire tracking and automatic junctions."""
    D = None   # Design, set per variant

    def __init__(self, title, file, paper='A4', comments=()):
        Sheet.__init__(self, title, paper=paper, rev='F', date='2026-12-14', comments=comments)
        self.file = file
        self.segs = []
        self.parts = {}
        self.anchors = []      # label / sheet-pin points that must split wires

    def part(self, ref, at, rot=0, mirror=False, unit=1, refpos=None, valpos=None, hide_val=False, justify=None, tpos='tr'):
        c = self.D.comps[ref]
        lib = 'RevF:' + symbol_for(ref, c['value'])
        if refpos is None and re.match(r'^U\d', ref):
            box = self.body_box(lib, unit)
            if box:
                x1, y1, x2, y2 = box
                X, Yc = at
                if tpos == 'br':
                    refpos = (round(X + x2 + 1.27, 4), round(Yc - y1 + 1.27, 4))
                    valpos = (round(X + x2 + 1.27, 4), round(Yc - y1 + 3.81, 4))
                elif tpos == 'tl':
                    refpos = (round(X + x1, 4), round(Yc - y2 - 3.81, 4))
                    valpos = (round(X + x1, 4), round(Yc - y2 - 1.27, 4))
                else:
                    refpos = (round(X + x2 + 1.27, 4), round(Yc - y2 - 3.81, 4))
                    valpos = (round(X + x2 + 1.27, 4), round(Yc - y2 - 1.27, 4))
                justify = justify or 'left'
        p = self.place(lib, ref, c['value'], at, rot=rot, unit=unit, mirror=mirror, fp=c['footprint'],
                       refpos=refpos, valpos=valpos, hide_val=hide_val, dnp=ref in self.D.dnp, justify=justify,
                       in_bom=ref not in {'H1','H2','H3','J7','J101','J201','J301'})
        if unit == 1:
            p.uuid = self.D.uuid[ref]
        self.parts[(ref, unit)] = p
        return p

    def notes(self, lines, at=None):
        x, y = at or (17.78, {'A4': 172.72, 'A3': 256.54}.get(self.paper, 172.72))
        self.text('Notes', (x, y), 1.524, bold=True)
        for i, l in enumerate(lines):
            self.text('%d. %s' % (i + 1, l), (x, y + 4.445 + i * 3.81))

    def body_box(self, lib, unit):
        raw = self.libsym(lib).raw
        m = re.search(r'_%d_1" \(rectangle \(start (\S+) (\S+)\) \(end (\S+) (\S+)\)' % unit, raw)
        if not m:
            return None
        a, b_, c, d = map(float, m.groups())
        return min(a, c), min(b_, d), max(a, c), max(b_, d)

    def P(self, ref, pin, unit=None):
        if unit is None:
            for (r, u), p in self.parts.items():
                if r == ref:
                    try:
                        return p.pin(pin)
                    except KeyError:
                        pass
            raise KeyError('%s.%s' % (ref, pin))
        return self.parts[(ref, unit)].pin(pin)

    def wire(self, *pts):
        pts = [(round(x, 4), round(y, 4)) for x, y in pts]
        for a, b in zip(pts, pts[1:]):
            if a != b:
                self.segs.append((a, b))

    # rails and ground
    def rail(self, name, pt, rot=0):
        if name == 'GND':
            return self.power('GND', pt, rot)
        return self.power(name, pt, rot, lib='RevF')

    # power-symbol references numbered across the whole design, not per sheet
    _count = {'pwr': 0, 'flg': 0}

    def power(self, name, at, rot=0, lib='power'):
        S._count['pwr'] += 1
        kw = {}
        if name == 'GND' and rot in (90, 270):   # sideways ground: keep the text clear of the symbol
            d = 5.08 if rot == 90 else -5.08
            kw = dict(refpos=at, valpos=(round(at[0] + d, 4), at[1]))
        return self.place('%s:%s' % (lib, name), '#PWR%03d' % S._count['pwr'], name, at, rot, **kw)

    def flag(self, at, rot=0, valpos=None, hide_val=True):
        S._count['flg'] += 1
        if valpos is None:
            valpos = (at[0], at[1] + (3.81 if rot == 180 else -3.81))
        return self.place('power:PWR_FLAG', '#FLG%03d' % S._count['flg'], 'PWR_FLAG', at, rot, valpos=valpos, hide_val=hide_val)

    def gnd(self, pt):
        return self.power('GND', pt, 0)

    def nc(self, pt):
        self.noconn(pt)

    def hl(self, name, pt, shape='input', side='left'):
        """Hierarchical label; side='left' puts the label text left of pt."""
        self.anchors.append(pt)
        self.hlabel(name, pt, shape=shape, rot=180 if side == 'left' else 0)

    def lbl(self, name, pt, rot=0):
        self.anchors.append(pt)
        self.label(name, pt, rot)

    # vertical 2-pin part with pin 1 at top point
    def vpart(self, ref, x, ytop, **kw):
        return self.part(ref, (x, round(ytop + 3.81, 4)), **kw)

    # horizontal 2-pin part with pin 1 at left point (R/C/L rotated)
    def hpart(self, ref, xleft, y, **kw):
        kw.setdefault('refpos', (round(xleft + 3.81, 4), round(y - 2.54, 4)))
        kw.setdefault('valpos', (round(xleft + 3.81, 4), round(y + 2.54, 4)))
        return self.part(ref, (round(xleft + 3.81, 4), y), rot=90, **kw)

    def decap(self, ref, x, yrail, gap=0, top_rail=None):
        """Vertical cap hanging below a horizontal rail at yrail, GND below."""
        ytop = yrail + gap
        self.vpart(ref, x, ytop)
        if gap:
            self.wire((x, yrail), (x, ytop))
        self.gnd((x, ytop + 7.62))
        if top_rail:
            self.rail(top_rail, (x, yrail))

    def pinpts(self):
        pins = []
        for p, props, pnums, *_ in self.symbols:
            seen = set()
            for pp in p.ls.pins:
                if pp['unit'] in (0, p.unit) and not pp['hidden']:
                    pt = p.pin(pp['num'])
                    pt = (round(pt[0], 4), round(pt[1], 4))
                    if pt not in seen:
                        seen.add(pt); pins.append(pt)
        return pins

    def split(self):
        pts = set(self.pinpts()) | set(self.anchors)
        for a, b in self.segs:
            pts.add(a); pts.add(b)
        out = []
        for a, b in self.segs:
            inner = []
            for pt in pts:
                if a[0] == b[0] == pt[0] and min(a[1], b[1]) < pt[1] < max(a[1], b[1]):
                    inner.append(pt)
                elif a[1] == b[1] == pt[1] and min(a[0], b[0]) < pt[0] < max(a[0], b[0]):
                    inner.append(pt)
            chain = [a] + sorted(inner, key=lambda p: abs(p[0] - a[0]) + abs(p[1] - a[1])) + [b]
            out += list(zip(chain, chain[1:]))
        # drop duplicates
        seen = set(); self.segs = []
        for a, b in out:
            k = tuple(sorted((a, b)))
            if k not in seen:
                seen.add(k); self.segs.append((a, b))

    def junctions(self):
        pins = self.pinpts()
        cnt = {}
        def add(pt, n):
            cnt[pt] = cnt.get(pt, 0) + n
        for a, b in self.segs:
            add(a, 1); add(b, 1)
        for pt in pins:
            add((round(pt[0], 4), round(pt[1], 4)), 1)
        for pt in list(cnt):
            for a, b in self.segs:
                if pt in (a, b):
                    continue
                if a[0] == b[0] == pt[0] and min(a[1], b[1]) < pt[1] < max(a[1], b[1]):
                    add(pt, 2)
                elif a[1] == b[1] == pt[1] and min(a[0], b[0]) < pt[0] < max(a[0], b[0]):
                    add(pt, 2)
        for pt, n in cnt.items():
            if n >= 3:
                self.junction(pt)

    def finish(self):
        self.split()
        self.junctions()
        for a, b in self.segs:
            Sheet.wire(self, a, b)


def bus_fan(s, group, members, bx, side='right', hl=None, shape='output', stub=2.54):
    """Wire each (member, pin_pt) horizontally into a vertical bus at x=bx with entries and labels.
    side: where the bus is relative to the pins. hl: (x, y) for the hierarchical bus label,
    reached from the bus top. Returns the bus top point."""
    ys = []
    for m, pt in members:
        x, y = pt
        if side == 'right':
            we = (round(bx - 2.54, 4), y)
            s.wire(pt, we)
            s.bus_entry((bx, round(y - 2.54, 4)), (-2.54, 2.54))
            s.lbl('%s.%s' % (group.split('{')[0], m), (round(x + stub, 4), y))
        else:
            we = (round(bx + 2.54, 4), y)
            s.wire(we, pt)
            s.bus_entry((bx, round(y - 2.54, 4)), (2.54, 2.54))
            s.lbl('%s.%s' % (group.split('{')[0], m), (round(bx + 3.81, 4), y))
        ys.append(round(y - 2.54, 4))
    top, bot = min(ys), max(ys)
    if hl:
        hx, hy = hl
        if hy < top:
            s.bus((bx, bot), (bx, hy), (hx, hy))
        else:
            s.bus((bx, top), (bx, hy), (hx, hy))
        s.hl(group, (hx, hy), shape, side='right' if hx > bx else 'left')
    else:
        s.bus((bx, top), (bx, bot))
    return (bx, top), (bx, bot)


def buck(s, u, X, Y, rin, cin, cboot, ind, rtop, rbot, couts, rout, diode=None, en='vin', flag=False):
    """Buck converter block around a 6-pin IC with VIN/EN left, CB/SW/FB right, GND bottom."""
    s.part(u, (X, Y), refpos=(X - 7.62, Y - 11.43), valpos=(X - 7.62, Y - 8.89), justify='left')
    vin = s.P(u, 'VIN'); enp = s.P(u, 'EN') if en else s.P(u, 'SHDN')
    cb = s.P(u, 'CB') if u == 'U40' else s.P(u, 'BST')
    sw, fb, gnd = s.P(u, 'SW'), s.P(u, 'FB'), s.P(u, 'GND')
    yi = Y - 10.16
    s.rail(rin, (X - 40.64, yi))
    s.wire((X - 40.64, yi), (X - 15.24, yi), (X - 15.24, vin[1]), vin)
    for i, c in enumerate(cin):
        s.decap(c, X - 27.94 - i * 10.16, yi)
    if en == 'vin':
        s.wire((X - 12.7, vin[1]), (X - 12.7, enp[1]), enp)
    else:
        s.nc(enp)
    s.gnd(gnd)
    # bootstrap cap over the top
    s.wire(cb, (X + 15.24, cb[1]), (X + 15.24, Y - 12.7))
    s.hpart(cboot, X + 15.24, Y - 12.7, refpos=(X + 19.05, Y - 16.51), valpos=(X + 19.05, Y - 8.89))
    s.wire((X + 22.86, Y - 12.7), (X + 22.86, sw[1]))
    s.wire(sw, (X + 30.48, sw[1]))
    s.hpart(ind, X + 30.48, sw[1], refpos=(X + 34.29, sw[1] - 6.35), valpos=(X + 34.29, sw[1] - 3.81))
    if diode:
        s.part(diode, (X + 25.4, sw[1] + 3.81), rot=270, refpos=(X + 29.21, sw[1] + 2.54), valpos=(X + 29.21, sw[1] + 5.08), justify='left')
        s.gnd((X + 25.4, sw[1] + 7.62))
    xo = X + 38.1
    xend = X + 58.42 + len(couts) * 10.16
    s.wire((xo, sw[1]), (xend, sw[1]))
    s.rail(rout, (xend, sw[1]))
    if flag:
        s.flag((xend - 5.08, sw[1]))
    # feedback divider
    xd = X + 48.26
    s.vpart(rtop, xd, sw[1]); s.vpart(rbot, xd, sw[1] + 7.62); s.gnd((xd, sw[1] + 15.24))
    s.wire(fb, (X + 12.7, fb[1]), (X + 12.7, Y + 17.78), (X + 43.18, Y + 17.78), (X + 43.18, sw[1] + 7.62), (xd, sw[1] + 7.62))
    for i, c in enumerate(couts):
        s.decap(c, X + 58.42 + i * 10.16, sw[1])


def ldo(s, u, X, Y, rin, cin, rout, cout, en_tie=True, tpos='tr'):
    """3-terminal regulator / ideal diode: IN+EN left, OUT right, GND bottom."""
    s.part(u, (X, Y), tpos=tpos)
    pins = {pp['name']: s.P(u, pp['num']) for pp in s.parts[(u, 1)].ls.pins if not pp['hidden']}
    vin = pins.get('IN') or pins.get('VDD'); en = pins['EN']; out = pins['OUT']
    s.rail(rin, (X - 22.86, vin[1]))
    s.wire((X - 22.86, vin[1]), vin)
    s.wire((X - 10.16, vin[1]), (X - 10.16, en[1]), en)
    if cin:
        s.decap(cin, X - 16.51, vin[1])
    s.gnd(pins['GND'])
    return out
