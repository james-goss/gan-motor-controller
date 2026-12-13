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
    for pin in pins:
        typ, side, off, pn, num, hide = pin[:6]
        L = pin[6] if len(pin) > 6 else 5.08
        if side == 'L': out.append(_pin(typ, -x2 - L, off, 0, pn, num, length=L, hide=hide))
        if side == 'R': out.append(_pin(typ, x2 + L, off, 180, pn, num, length=L, hide=hide))
        if side == 'T': out.append(_pin(typ, off, y2 + L, 270, pn, num, length=L, hide=hide))
        if side == 'B': out.append(_pin(typ, off, -y2 - L, 90, pn, num, length=L, hide=hide))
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

def _amc(name, lcsc, desc):
    return box_symbol(
        name, 'U', 20.32, 25.4,
        [('power_in', 'L', 10.16, 'AVDD', '1', False),
         ('passive', 'L', 2.54, 'AGND', '4', False),
         ('input', 'L', -5.08, 'AINN', '3', False),
         ('input', 'L', -10.16, 'AINP', '2', False),
         ('power_in', 'R', 10.16, 'DVDD', '8', False),
         ('power_in', 'R', 2.54, 'DGND', '5', False),
         ('input', 'R', -5.08, 'CLKIN', '7', False),
         ('output', 'R', -10.16, 'DOUT', '6', False)],
        {'Footprint': 'Package_SO:SOIC-8_7.5x5.85mm_P1.27mm', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/amc1306m05.pdf',
         'LCSC': lcsc, 'MPN': name + 'DWVR'},
        desc + ' Pins laid out as the package: isolated side left (1-4), digital side right (5-8).', 'isolated delta-sigma modulator')

AMC05 = _amc('AMC1306M05', 'C701717', 'Reinforced isolated delta-sigma modulator, +/-50 mV input, SOIC-8 wide.')
AMC25 = _amc('AMC1306M25', 'C471874', 'Reinforced isolated delta-sigma modulator, +/-250 mV input, SOIC-8 wide.')

INA241 = box_symbol(
    'INA241A3', 'U', 15.24, 20.32,
    [('input', 'L', 2.54, 'IN-', '1', False),
     ('input', 'L', -2.54, 'IN+', '8', False),
     ('output', 'R', 0, 'OUT', '5', False),
     ('power_in', 'T', 0, 'VS', '6', False),
     ('no_connect', 'T', 5.08, 'NC', '4', True),
     ('power_in', 'B', -5.08, 'GND', '2', False),
     ('input', 'B', 0, 'REF2', '3', False),
     ('input', 'B', 5.08, 'REF1', '7', False)],
    {'Footprint': 'Package_TO_SOT_SMD:SOT-23-8', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/ina241a.pdf',
     'LCSC': 'C6051860', 'MPN': 'INA241A3IDDFR'},
    'Current sense amplifier, -5 to 110 V common mode, gain 50 V/V, SOT-23-8', 'current sense amplifier')

TLV3201 = box_symbol(
    'TLV3201', 'U', 12.7, 15.24,
    [('input', 'L', 5.08, 'IN-', '4', False),
     ('input', 'L', -5.08, 'IN+', '3', False),
     ('output', 'R', 0, 'OUT', '1', False),
     ('power_in', 'T', 0, 'V+', '5', False),
     ('power_in', 'B', 0, 'V-', '2', False)],
    {'Footprint': 'Package_TO_SOT_SMD:SOT-23-5', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/tlv3201.pdf',
     'LCSC': 'C105188', 'MPN': 'TLV3201AIDBVR'},
    '40 ns push-pull comparator, 2.7 to 5.5 V, SOT-23-5', 'comparator')

FF74 = box_symbol(
    'SN74LVC1G74', 'U', 20.32, 20.32,
    [('input', 'L', 5.08, 'D', '2', False),
     ('input', 'L', 0, '~{CLR}', '6', False),
     ('input', 'L', -5.08, 'CLK', '1', False),
     ('output', 'R', 5.08, 'Q', '5', False),
     ('output', 'R', -5.08, '~{Q}', '3', False),
     ('power_in', 'T', -5.08, 'VCC', '8', False),
     ('input', 'T', 2.54, '~{PRE}', '7', False),
     ('power_in', 'B', 0, 'GND', '4', False)],
    {'Footprint': 'Package_SO:VSSOP-8_2.3x2mm_P0.5mm', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf',
     'LCSC': 'C70285', 'MPN': 'SN74LVC1G74DCUR'},
    'D flip-flop with clear and preset, VSSOP-8 (one symbol, supply pins included)', 'flip-flop')

AND1 = box_symbol(
    'SN74LVC1G08', 'U', 10.16, 15.24,
    [('input', 'L', 2.54, 'A', '1', False),
     ('input', 'L', -2.54, 'B', '2', False),
     ('output', 'R', 0, 'Y', '4', False),
     ('power_in', 'T', 0, 'VCC', '5', False),
     ('power_in', 'B', 0, 'GND', '3', False)],
    {'Footprint': 'Package_TO_SOT_SMD:SOT-23-5', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf',
     'LCSC': 'C7666', 'MPN': 'SN74LVC1G08DBVR'},
    'Single 2-input AND gate, SOT-23-5 (one symbol, supply pins included)', 'AND gate')

LM75B = box_symbol(
    'LM75B', 'U', 15.24, 20.32,
    [('bidirectional', 'L', 7.62, 'SDA', '1', False),
     ('input', 'L', 2.54, 'SCL', '2', False),
     ('input', 'L', -2.54, 'A0', '7', False),
     ('input', 'L', -5.08, 'A1', '6', False),
     ('input', 'L', -7.62, 'A2', '5', False),
     ('open_collector', 'R', 7.62, 'OS', '3', False),
     ('power_in', 'T', 0, 'VCC', '8', False),
     ('power_in', 'B', 0, 'GND', '4', False)],
    {'Footprint': 'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm', 'Datasheet': 'https://www.nxp.com/docs/en/data-sheet/LM75B.pdf',
     'LCSC': 'C34565', 'MPN': 'LM75BD,118'},
    'I2C digital temperature sensor, SOIC-8', 'temperature sensor')

LM5164 = box_symbol(
    'LM5164', 'U', 15.24, 30.48,
    [('power_in', 'L', 5.08, 'VIN', '2', False),
     ('input', 'L', -2.54, 'EN/UVLO', '3', False),
     ('passive', 'L', -7.62, 'RON', '4', False),
     ('passive', 'R', 5.08, 'BST', '7', False),
     ('output', 'R', -2.54, 'SW', '8', False),
     ('input', 'R', -7.62, 'FB', '5', False),
     ('power_in', 'B', 0, 'GND', '1', False),
     ('passive', 'B', 0, 'EP', '9', True),
     ('open_collector', 'B', -5.08, 'PGOOD', '6', False)],
    {'Footprint': 'Package_SO:TI_SO-PowerPAD-8_ThermalVias', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/lm5164.pdf',
     'LCSC': 'C477928', 'MPN': 'LM5164DDAR'},
    '100 V 1 A synchronous buck converter (COT), SO PowerPAD-8', 'buck regulator')

XC6206 = box_symbol(
    'XC6206P332MR', 'U', 15.24, 10.16,
    [('power_in', 'L', 0, 'VIN', '3', False),
     ('power_out', 'R', 0, 'VOUT', '2', False),
     ('power_in', 'B', 0, 'GND', '1', False)],
    {'Footprint': 'Package_TO_SOT_SMD:SOT-23-3', 'Datasheet': 'https://www.torexsemi.com/file/xc6206/XC6206.pdf',
     'LCSC': 'C5446', 'MPN': 'XC6206P332MR-G'},
    '3.3 V 200 mA LDO, SOT-23', 'LDO regulator')

B0505S = box_symbol(
    'B0505S-1WR3', 'PS', 15.24, 12.7,
    [('power_in', 'L', 3.81, 'Vin', '2', False),
     ('power_in', 'L', -3.81, 'GND', '1', False),
     ('power_out', 'R', 3.81, '+Vo', '4', False),
     ('power_out', 'R', -3.81, '0V', '3', False)],
    {'Footprint': 'Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical', 'Datasheet': 'https://www.mornsun-power.com/html/pdf/B0505S-1WR3.html',
     'LCSC': 'C7465178', 'MPN': 'B0505S-1WR3'},
    '1 W isolated DC-DC, 5 V in, 5 V out, 1.5 kV isolation, SIP-4 (footprint is a 2.54 mm placeholder)', 'isolated DC-DC')

HT7533 = box_symbol(
    'HT7533-1', 'U', 15.24, 7.62,
    [('power_in', 'L', 1.27, 'VIN', '2', False),
     ('power_out', 'R', 1.27, 'VOUT', '3', False),
     ('power_in', 'B', 0, 'GND', '1', False, 2.54)],
    {'Footprint': 'Package_TO_SOT_SMD:SOT-89-3', 'Datasheet': 'https://www.holtek.com/documents/10179/116711/HT75xx-1v250.pdf',
     'LCSC': 'C14289', 'MPN': 'HT7533-1'},
    '3.3 V 100 mA LDO, 30 V input, SOT-89', 'LDO regulator')

ALL = [HT7533, LMG2100, AND2, AMC05, AMC25, INA241, TLV3201, FF74, AND1, LM75B, LM5164, XC6206, B0505S]

def write(path):
    with open(path, 'w') as f:
        f.write('(kicad_symbol_lib (version 20241209) (generator "schgen") (generator_version "9.0")\n')
        for s in ALL:
            f.write(s + '\n')
        f.write(')\n')
