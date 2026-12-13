"""Project symbol library for parts KiCad does not ship (written as .kicad_sym)."""

def _pin(typ, x, y, ang, name, num, length=5.08, hide=False):
    return ('(pin %s line (at %s %s %s) (length %s)%s (name "%s" (effects (font (size 1.27 1.27)))) '
            '(number "%s" (effects (font (size 1.27 1.27)))))' % (typ, x, y, ang, length, ' (hide yes)' if hide else '', name, num))

def _prop(k, v, x, y, hide=False, justify=None):
    j = ' (justify %s)' % justify if justify else ''
    return '(property "%s" "%s" (at %s %s 0) (effects (font (size 1.27 1.27))%s%s))' % (k, v, x, y, j, ' (hide yes)' if hide else '')

def box_symbol(name, ref, w, h, pins, props, desc, kw=''):
    """pins: (type, side, offset, name, num, hide). side: L R T B. Box centred on origin."""
    x2, y2 = w / 2, h / 2
    out = ['(symbol "%s" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)' % name,
           _prop('Reference', ref, -x2, y2 + 1.27, justify='left'),
           _prop('Value', name, -x2, -y2 - 1.27, justify='left')]
    for k, v in props.items():
        out.append(_prop(k, v, 0, 0, hide=True))
    out.append(_prop('Description', desc, 0, 0, hide=True))
    out.append(_prop('ki_keywords', kw, 0, 0, hide=True))
    out.append('(symbol "%s_0_1" (rectangle (start %s %s) (end %s %s) (stroke (width 0.254) (type default)) (fill (type background))))' % (name, -x2, y2, x2, -y2))
    out.append('(symbol "%s_1_1"' % name)
    for typ, side, off, pn, num, hide in pins:
        if side == 'L': out.append(_pin(typ, -x2 - 5.08, off, 0, pn, num, hide=hide))
        if side == 'R': out.append(_pin(typ, x2 + 5.08, off, 180, pn, num, hide=hide))
        if side == 'T': out.append(_pin(typ, off, y2 + 5.08, 270, pn, num, hide=hide))
        if side == 'B': out.append(_pin(typ, off, -y2 - 5.08, 90, pn, num, hide=hide))
    out.append('))')
    return '\n'.join(out)

LMG2100 = box_symbol(
    'LMG2100R044', 'U', 20.32, 25.4,
    [('input', 'L', 10.16, 'HI', '12', False),
     ('input', 'L', 5.08, 'LI', '13', False),
     ('power_in', 'L', -2.54, 'VCC', '14', False),
     ('passive', 'L', -10.16, 'AGND', '15', False),
     ('passive', 'R', 10.16, 'VIN', '7', False),
     ('passive', 'R', 2.54, 'HB', '10', False),
     ('passive', 'R', -5.08, 'HS', '11', False),
     ('passive', 'R', -10.16, 'SW', '5', False),
     ('passive', 'B', 0, 'PGND', '6', False),
     ('passive', 'B', 0, 'PGND', '17', True)] +
    [('no_connect', 'T', 0, 'NC', n, True) for n in ('1', '2', '3', '4', '8', '9', '16')],
    {'Footprint': 'gan_power:TI_VQFN-17_RAR0017A', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/lmg2100r044.pdf',
     'LCSC': 'C22453052', 'MPN': 'LMG2100R044RARR'},
    '100 V 35 A GaN half-bridge with integrated driver, 4.4 mOhm, VQFN-17 5.5x4.5 mm', 'GaN half-bridge power stage')

AND2 = box_symbol(
    'SN74LVC2G08DCUR', 'U', 15.24, 25.4,
    [('input', 'L', 10.16, '1A', '1', False),
     ('input', 'L', 5.08, '1B', '2', False),
     ('input', 'L', -5.08, '2A', '5', False),
     ('input', 'L', -10.16, '2B', '6', False),
     ('output', 'R', 7.62, '1Y', '7', False),
     ('output', 'R', -7.62, '2Y', '3', False),
     ('power_in', 'T', 0, 'VCC', '8', False),
     ('power_in', 'B', 0, 'GND', '4', False)],
    {'Footprint': 'Package_SO:VSSOP-8_2.3x2mm_P0.5mm', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/sn74lvc2g08.pdf',
     'LCSC': 'C91875', 'MPN': 'SN74LVC2G08DCUR'},
    'Dual 2-input AND gate, 1.65 to 5.5 V, VSSOP-8 (one symbol, supply pins included)', 'AND gate')

def write(path):
    with open(path, 'w') as f:
        f.write('(kicad_symbol_lib (version 20241209) (generator "schgen") (generator_version "9.0")\n')
        f.write(LMG2100 + '\n')
        f.write(AND2 + '\n')
        f.write(')\n')
