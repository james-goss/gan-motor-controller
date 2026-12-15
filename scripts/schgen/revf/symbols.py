"""Rev F symbol library (RevF.kicad_sym), drawn in a traditional style.

Pin numbers and names match the earlier per-reference F_* symbols exactly, so the
netlist and the PCB pads do not change. Only the drawing and pin order change:
power on top, ground on the bottom, inputs left, outputs right.
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from sexp import find_block

KSYM = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols'
G = 2.54


def _f(v):
    v = round(v, 4)
    return ('%d' % v) if v == int(v) else ('%s' % v)


def _pin(typ, x, y, ang, name, num, length, hide=False, hide_num=False):
    return ('(pin %s line (at %s %s %s) (length %s)%s (name "%s" (effects (font (size 1.27 1.27)))) '
            '(number "%s" (effects (font (size 1.27 1.27))%s)))' % (
                typ, _f(x), _f(y), ang, _f(length), ' (hide yes)' if hide else '', name, num,
                ' (hide yes)' if hide_num else ''))


def _prop(k, v, x, y, hide=False, justify=None):
    j = ' (justify %s)' % justify if justify else ''
    return '(property "%s" "%s" (at %s %s 0) (effects (font (size 1.27 1.27))%s%s))' % (
        k, v, _f(x), _f(y), j, ' (hide yes)' if hide else '')


class IC:
    """Box symbol. sides: dict L/R/T/B -> list of pin numbers or None (gap).
    pins: num -> (name, type). Hidden pins (e.g. NC) listed in 'hidden'."""

    def __init__(self, name, pins, sides, w=None, hidden=(), desc='', units=None, ref='U'):
        self.name, self.pins, self.desc, self.ref = name, pins, desc, ref
        # units: list of (sides, w) ; single unit otherwise
        self.units = units or [(sides, w)]
        self.hidden = hidden

    def text(self):
        out = ['(symbol "%s" (pin_names (offset 0.762)) (exclude_from_sim no) (in_bom yes) (on_board yes)' % self.name]
        s0, w0 = self.units[0]
        geo0 = self._geo(s0, w0)
        out.append(_prop('Reference', self.ref, -geo0[0], geo0[1] + 1.27, justify='left'))
        out.append(_prop('Value', self.name, -geo0[0], -geo0[3] - 1.27, justify='left top'))
        out.append(_prop('Footprint', '', 0, 0, hide=True))
        out.append(_prop('Datasheet', '', 0, 0, hide=True))
        out.append(_prop('Description', self.desc, 0, 0, hide=True))
        for ui, (sides, w) in enumerate(self.units, 1):
            x2, ytop, _, ybot = self._geo(sides, w)
            out.append('(symbol "%s_%d_1" (rectangle (start %s %s) (end %s %s) (stroke (width 0.254) (type default)) (fill (type background)))' % (
                self.name, ui, _f(-x2), _f(ytop), _f(x2), _f(-ybot)))
            L = G
            for side, lst in sides.items():
                n = len(lst)
                for i, num in enumerate(lst):
                    if num is None:
                        continue
                    nm, typ = self.pins[num]
                    if side in 'LR':
                        y = ytop - G - i * G
                        if side == 'L':
                            out.append(_pin(typ, -x2 - L, y, 0, nm, num, L))
                        else:
                            out.append(_pin(typ, x2 + L, y, 180, nm, num, L))
                    else:
                        x = (i - (n - 1) / 2) * G if n % 2 else (i - (n - 1) / 2) * 2 * G
                        if side == 'T':
                            out.append(_pin(typ, x, ytop + L, 270, nm, num, L))
                        else:
                            out.append(_pin(typ, x, -ybot - L, 90, nm, num, L))
            if ui == 1:
                for num in self.hidden:
                    nm, typ = self.pins[num]
                    out.append(_pin(typ, 0, 0, 0, nm, num, 0, hide=True))
            out.append(')')
        out.append('(embedded_fonts no))')
        return '\n'.join(out)

    @staticmethod
    def _geo(sides, w):
        nl = max(len(sides.get('L', [])), len(sides.get('R', [])), 1)
        h = (nl + 1) * G
        # box top at 0+, keep pins on grid: top edge at y=+G*k
        ytop = round(((nl + 1) // 2) * G, 4)
        ybot = round(h - ytop, 4)
        nt = max(len(sides.get('T', [])), len(sides.get('B', [])))
        w = w or max(5 * G, (nt + 1) * G)
        x2 = w / 2
        return x2, ytop, None, ybot


def stock(lib, name, newname, pin_names=None, pin_nums=None, hide_pin_names=None):
    raw = find_block(open(os.path.join(KSYM, lib + '.kicad_sym')).read(), name)
    raw = raw.replace('(symbol "%s"' % name, '(symbol "%s"' % newname, 1)
    raw = re.sub(r'\(symbol "%s_(\d+_\d+)"' % re.escape(name), lambda m: '(symbol "%s_%s"' % (newname, m.group(1)), raw)
    if pin_names:
        raw = _map_pins(raw, pin_names)
    raw = re.sub(r'\(property "(Footprint|Datasheet|ki_fp_filters)" "[^"]*"', lambda m: '(property "%s" ""' % m.group(1), raw)
    return raw


def _blocks(raw, head):
    i = 0
    while True:
        i = raw.find(head, i)
        if i < 0:
            return
        d = 0; j = i; inq = False
        while True:
            c = raw[j]
            if inq:
                if c == '\\': j += 1
                elif c == '"': inq = False
            elif c == '"': inq = True
            elif c == '(': d += 1
            elif c == ')':
                d -= 1
                if d == 0:
                    break
            j += 1
        yield i, j + 1
        i = j + 1


def _map_pins(raw, pin_names):
    out = []; last = 0
    for a, b in _blocks(raw, '(pin '):
        blk = raw[a:b]
        num = re.search(r'\(number "([^"]*)"', blk).group(1)
        if num in pin_names:
            blk = re.sub(r'\(name "[^"]*"', '(name "%s"' % pin_names[num], blk)
        out.append(raw[last:a]); out.append(blk); last = b
    out.append(raw[last:])
    return ''.join(out)


def power_sym(name):
    """Rail symbol like power:+5V, net name = name."""
    raw = stock('power', '+5V', name)
    raw = raw.replace('"+5V"', '"%s"' % name)
    raw = re.sub(r'\(property "Description" "(?:[^"\\]|\\.)*"', '(property "Description" "Power rail %s"' % name, raw)
    return raw


def build(pinsrc):
    """pinsrc: dict symbolname -> {num: (name, type)} read from the old library."""
    P = pinsrc
    syms = []
    # passives
    syms.append(stock('Device', 'R', 'R'))
    syms.append(stock('Device', 'C', 'C'))
    syms.append(stock('Device', 'L', 'L'))
    syms.append(stock('Device', 'D_Schottky', 'D_Schottky'))
    syms.append(stock('Device', 'D_Zener', 'D_TVS'))
    syms.append(stock('Device', 'LED', 'LED'))
    syms.append(stock('Device', 'Thermistor_NTC', 'Thermistor_NTC'))
    syms.append(stock('Device', 'Crystal_GND24', 'Crystal_GND24', pin_names={'1': 'X', '2': 'GND', '3': 'X', '4': 'GND'}))
    syms.append(stock('Mechanical', 'MountingHole_Pad', 'MountingHole_Pad', pin_names={'1': 'CASE'}))
    syms.append(stock('Connector', 'USB_C_Receptacle_USB2.0_16P', 'USB_C_Receptacle', pin_names={'SH': 'SH'}))
    for r in ('VIN', 'BUS', 'GATE5', 'SYS5', 'USB5', 'V33', 'CORE', 'AUX18'):
        syms.append(power_sym(r))

    def ic(name, src, sides, w=None, hidden=(), desc='', ref='U', types=None):
        pins = dict(P[src])
        if types:
            for k, t in types.items():
                pins[k] = (pins[k][0], t)
        syms.append(IC(name, pins, sides, w, hidden, desc, ref=ref).text())

    pas = {'1': 'passive', '2': 'passive'}
    # connectors
    ic('XT30_Male', 'J1', {'R': ['1', '2']}, w=10.16, ref='J', types=pas, desc='XT30 PCB plug')
    ic('Conn_PH_3', 'J4', {'L': ['1', '2', '3']}, w=10.16, ref='J', types={'1': 'passive', '2': 'passive', '3': 'passive'}, desc='JST PH 3-pin')
    ic('PhasePad', 'J101', {'L': ['1']}, w=10.16, ref='J', types={'1': 'passive'}, desc='Motor phase lead pad')
    ic('TC2030', 'J7', {'L': ['1', '4', '2', '6', '5', '3']}, w=10.16, ref='J',
       types={k: 'passive' for k in '123456'}, desc='Tag-Connect TC2030 JTAG')
    # power
    ic('LMR16006Y', 'U40', {'L': ['5', None, '4'], 'R': ['1', '6', None, '3'], 'B': ['2']}, w=15.24)
    ic('MAX40200', 'U41', {'L': ['1', None, '3'], 'R': ['5'], 'B': ['2']}, w=15.24, hidden=('4',),
       types={'5': 'passive'})  # OR-ed outputs: passive, as on U50 in the source design
    ic('TPS562242', 'U42', {'L': ['1', None, '5'], 'R': ['4', '2', None, '6'], 'B': ['3']}, w=15.24)
    ic('TPS7A2018', 'U44', {'L': ['1', None, '3'], 'R': ['5'], 'B': ['2']}, w=15.24, hidden=('4',))
    # bridge
    for v, src in (('LMG2100R026', 'U101'), ('LMG2100R044', 'U101_044')):
        if src not in P:
            continue
        # AGND is the internally referenced low-side source, used only for local bypass.
        P[src]['15'] = ('AGND', 'passive')
        pg = [k for k in ('6', '17', '18') if k in P[src]]
        ic(v, src, {'L': ['12', '13', None, None, '14', None, '15', None], 'R': ['7', None, '10', '11', None, '5', None, None], 'B': pg},
           w=20.32, hidden=('1', '2', '3', '4', '8', '9', '16'))
    ic('SN74LVC2G08', 'U102', {'L': ['1', '2', None, '6', '5'], 'R': [None, '7', None, '3'], 'T': ['8'], 'B': ['4']}, w=15.24)
    # sensing
    ic('INA241A3', 'U103', {'L': ['8', None, '1', None, '7', '3', None, None], 'R': [None, '5'], 'T': ['6'], 'B': ['2', '4']}, w=15.24)
    ic('ADS7853', 'U20', {'L': [None, '1', None, '8', None, '3', None, '6', None, None, None],
                          'R': [None, '11', '12', '10', None, '13', '14', None, None, None, None], 'T': ['16', '9'], 'B': ['2', '7', '15', '4', '5']}, w=25.4)
    ic('Oscillator_4pin', 'Y1', {'L': [None, '1', None], 'R': [None, '3', None], 'T': [None, '4'], 'B': ['2', None]}, w=15.24, ref='Y',
       desc='4-pin clock oscillator')
    ic('REF3030', 'U21', {'L': ['1'], 'R': ['2'], 'B': ['3']}, w=15.24)
    ic('AS5047P', 'U30', {'L': [None, '5'], 'R': ['1', '2', '4', '3', None, '7', '6', '14', None, '10', '9', '8'],
                          'T': ['11', '12'], 'B': ['13']}, w=20.32)
    ic('INA293A2', 'U5', {'L': ['4', None, '3'], 'R': [None, '1'], 'T': ['5'], 'B': ['2']}, w=15.24)
    ic('TLV3201', 'U4', {'L': ['3', None, '4'], 'R': [None, '1'], 'T': ['5'], 'B': ['2']}, w=15.24)
    ic('SN74LVC1G74', 'U6', {'L': ['2', None, None, None, '1', None, None], 'R': ['5', None, None, None, '3', None, None], 'T': ['7', '8'], 'B': ['6', '4']}, w=15.24)
    ic('SN74LVC1G08', 'U7', {'L': ['1', None, '2'], 'R': [None, '4'], 'T': ['5'], 'B': ['3']}, w=15.24)
    ic('ADS1115', 'U49', {'L': ['4', '5', '6', '7', None, '1'], 'R': ['9', '10', None, '2'], 'T': ['8'], 'B': ['3']}, w=15.24)
    # comms
    ic('TCAN1044AVDRBRQ1', 'U48', {'L': ['1', '4', None, None, '8', None], 'R': ['7', None, '6', None, None, None], 'T': ['3', '5'], 'B': ['2', '9']}, w=20.32)
    ic('CH347F', 'U46', {'L': ['3', None, '1', '2'] + [None] * 14 + ['27', '28'],
                         'R': ['23', None, '26', None, '25', None, '24', '9', None, '19', '22', '17', '18', '10', None, '4', '5', None,
                               '14', '16', '15', '13', '7', None, '11', '12', '8'],
                         'T': ['21', '6'], 'B': ['20', '29']}, w=20.32)
    ic('USBLC6-2SC6', 'U47', {'L': ['3', None, '1', None], 'R': ['4', None, '6', None], 'T': ['5'], 'B': ['2']}, w=15.24)
    ic('W25Q64JV', 'U45', {'L': [None, '6'], 'R': ['1', '5', '2'], 'T': ['8', '3', '7'], 'B': ['4', '9']}, w=20.32)
    syms.append(fpga(P['U10']))
    return syms


def fpga(pins):
    """XC7S25-CSGA225: five units. 1 config/bank 0, 2 bank 14, 3 bank 15, 4 bank 34, 5 power."""
    byname = {}
    for num, (nm, t) in pins.items():
        byname.setdefault(nm, []).append(num)

    def bank(b, used):
        io = list(used) + sorted([n for n, (nm, t) in pins.items()
                                  if nm.startswith('IO') and nm.endswith('_%d' % b) and n not in used],
                                 key=lambda n: pins[n][0])
        vcco = sorted(byname['VCCO_%d' % b])
        half = (len(io) + 1) // 2
        return {'L': io[:half], 'R': io[half:], 'T': vcco}, 76.2

    nb = lambda nm: sorted(byname[nm])
    u1 = {'L': nb('PROGRAM_B_0') + [None] + nb('INIT_B_0') + [None] + nb('DONE_0') + [None] +
               nb('M0_0') + [None] + nb('CFGBVS_0') + [None] + nb('M1_0') + nb('M2_0') + [None, None] +
               nb('TCK_0') + nb('TMS_0') + nb('TDI_0') + nb('TDO_0'),
          'R': nb('CCLK_0') + [None, None] + nb('GNDADC_0') + nb('VREFP_0') + nb('VREFN_0') + nb('VP_0') + nb('VN_0') +
               [None] + nb('DXP_0') + nb('DXN_0') + [None] + nb('VCCBATT_0') + [None, None] + nb('VCCADC_0'),
          'T': nb('VCCO_0')}
    return _Multi(pins, [(u1, 40.64), bank(14, ['K11', 'L11', 'H14', 'H15']), bank(15, USED15), bank(34, USED34),
                         ({'L': nb('VCCINT') + [None] + nb('VCCBRAM') + [None] + nb('VCCAUX'), 'R': nb('GND')}, 20.32)]).text()


# order used pins at the top of each bank, grouped by function
USED15 = ['B13', None, 'A5', 'A6', 'A8', None, 'D11', 'C6', 'C7', 'D7', 'D8', None, 'B6', 'A7', 'C9', 'C8']
USED34 = ['M1', 'L1', 'M4', 'M3', 'N2', 'M2', None, 'P3', 'N3', 'P1', None, 'N4', 'P2', None, 'R4', 'R3', 'R2', None, 'N1']


class _Multi(IC):
    def __init__(self, pins, units):
        IC.__init__(self, 'XC7S25-1CSGA225I', pins, None, units=units,
                    desc='Spartan-7 FPGA, CSGA225. Unit A config/bank 0, B bank 14, C bank 15, D bank 34, E core power')
