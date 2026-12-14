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
    {'Footprint': 'gan_power:TI_VQFN-17_RAR0017B', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/lmg2100r044.pdf',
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

AMC3306 = box_symbol(
    'AMC3306M05', 'U', 30.48, 40.64,
    [('power_out', 'L', 17.78, 'DCDC_OUT', '1', False),
     ('power_in', 'L', 15.24, 'HLDO_IN', '3', False),
     ('power_out', 'L', 7.62, 'HLDO_OUT', '5', False),
     ('passive', 'L', 0, 'DCDC_HGND', '2', False),
     ('passive', 'L', -2.54, 'HGND', '8', False),
     ('input', 'L', -7.62, 'INN', '7', False),
     ('input', 'L', -15.24, 'INP', '6', False),
     ('no_connect', 'L', -17.78, 'NC', '4', True),
     ('power_in', 'R', 17.78, 'VDD', '12', False),
     ('power_out', 'R', 10.16, 'LDO_OUT', '13', False),
     ('power_in', 'R', 7.62, 'DCDC_IN', '16', False),
     ('open_collector', 'R', 2.54, 'DIAG', '14', False),
     ('power_in', 'R', -2.54, 'GND', '9', False),
     ('passive', 'R', -5.08, 'DCDC_GND', '15', False),
     ('input', 'R', -10.16, 'CLKIN', '11', False),
     ('output', 'R', -15.24, 'DOUT', '10', False)],
    {'Footprint': 'Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/amc3306m05.pdf',
     'LCSC': 'C2878495', 'MPN': 'AMC3306M05DWER'},
    'Reinforced isolated delta-sigma modulator with integrated isolated DC/DC, +/-50 mV input, SOIC-16 wide. '
    'High side left (pins 1-8), low side right (9-16).', 'isolated delta-sigma modulator')

INA241 = box_symbol(
    'INA241A3', 'U', 15.24, 20.32,
    [('input', 'L', 2.54, 'IN-', '1', False),
     ('input', 'L', -2.54, 'IN+', '8', False),
     ('output', 'R', 0, 'OUT', '5', False),
     ('power_in', 'T', 0, 'VS', '6', False),
     ('passive', 'B', 2.54, 'RSVD', '4', False),
     ('power_in', 'B', -5.08, 'GND', '2', False),
     ('input', 'B', 0, 'REF2', '3', False),
     ('input', 'B', 5.08, 'REF1', '7', False)],
    {'Footprint': 'Package_TO_SOT_SMD:SOT-23-8', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/ina241a.pdf',
     'LCSC': 'C6051860', 'MPN': 'INA241A3IDDFR'},
    'Current sense amplifier, -5 to 110 V common mode, gain 50 V/V, SOT-23-8', 'current sense amplifier')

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

XC6206 = box_symbol(
    'XC6206P332MR', 'U', 15.24, 10.16,
    [('power_in', 'L', 0, 'VIN', '3', False),
     ('power_out', 'R', 0, 'VOUT', '2', False),
     ('power_in', 'B', 0, 'GND', '1', False)],
    {'Footprint': 'Package_TO_SOT_SMD:SOT-23-3', 'Datasheet': 'https://www.torexsemi.com/file/xc6206/XC6206.pdf',
     'LCSC': 'C5446', 'MPN': 'XC6206P332MR-G'},
    '3.3 V 200 mA LDO, SOT-23', 'LDO regulator')

LMV7235 = box_symbol(
    'LMV7235', 'U', 12.7, 15.24,
    [('input', 'L', 5.08, 'IN-', '4', False),
     ('input', 'L', -5.08, 'IN+', '3', False),
     ('open_collector', 'R', 0, 'OUT', '1', False),
     ('power_in', 'T', 0, 'V+', '5', False),
     ('power_in', 'B', 0, 'V-', '2', False)],
    {'Footprint': 'Package_TO_SOT_SMD:SOT-23-5', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/lmv7235.pdf',
     'LCSC': 'C2684612', 'MPN': 'LMV7235M5X/NOPB'},
    '75 ns comparator with open-drain output, 2.7 to 5.5 V, SOT-23-5', 'comparator')

ADS1115 = box_symbol(
    'ADS1115', 'U', 25.4, 25.4,
    [('bidirectional', 'L', 5.08, 'SDA', '9', False),
     ('input', 'L', 0, 'SCL', '10', False),
     ('input', 'L', -5.08, 'ADDR', '1', False),
     ('open_collector', 'L', -10.16, 'ALERT/RDY', '2', False),
     ('input', 'R', 5.08, 'AIN0', '4', False),
     ('input', 'R', 0, 'AIN1', '5', False),
     ('input', 'R', -5.08, 'AIN2', '6', False),
     ('input', 'R', -10.16, 'AIN3', '7', False),
     ('power_in', 'T', 0, 'VDD', '8', False),
     ('power_in', 'B', 2.54, 'GND', '3', False)],
    {'Footprint': 'Package_SO:MSOP-10_3x3mm_P0.5mm', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/ads1115.pdf',
     'LCSC': 'C37593', 'MPN': 'ADS1115IDGSR'},
    '16-bit 4-channel I2C ADC with PGA, VSSOP-10', 'ADC')

LMR38010 = box_symbol(
    'LMR38010', 'U', 15.24, 30.48,
    [('power_in', 'L', 5.08, 'VIN', '3', False),
     ('input', 'L', 0, 'EN', '2', False),
     ('passive', 'L', -5.08, 'RT/SYNC', '4', False),
     ('passive', 'R', 5.08, 'BOOT', '7', False),
     ('output', 'R', -2.54, 'SW', '8', False),
     ('input', 'R', -7.62, 'FB', '5', False),
     ('power_in', 'B', 0, 'GND', '1', False),
     ('passive', 'B', 0, 'EP', '9', True),
     ('open_collector', 'B', 5.08, 'PG', '6', False)],
    {'Footprint': 'gan_power:TI_SO-PowerPAD-8_ThermalVias', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/lmr38010.pdf',
     'LCSC': 'C5219310', 'MPN': 'LMR38010SDDAR'},
    '80 V 1 A synchronous buck converter, internal compensation, SO PowerPAD-8', 'buck regulator')


INA241A2 = box_symbol(
    'INA241A2', 'U', 15.24, 20.32,
    [('input', 'L', 2.54, 'IN-', '1', False),
     ('input', 'L', -2.54, 'IN+', '8', False),
     ('output', 'R', 0, 'OUT', '5', False),
     ('power_in', 'T', 0, 'VS', '6', False),
     ('passive', 'B', 2.54, 'RSVD', '4', False),
     ('power_in', 'B', -5.08, 'GND', '2', False),
     ('input', 'B', 0, 'REF2', '3', False),
     ('input', 'B', 5.08, 'REF1', '7', False)],
    {'Footprint': 'Package_SO:VSSOP-8_3x3mm_P0.65mm', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/ina241a.pdf',
     'LCSC': '', 'MPN': 'INA241A2IDGKR'},
    'Current sense amplifier, -5 to 110 V common mode, PWM rejection, gain 20 V/V, VSSOP-8', 'current sense amplifier')

ADS7853 = box_symbol(
    'ADS7853', 'U', 25.4, 30.48,
    [('input', 'L', 10.16, 'AINP_A', '1', False),
     ('input', 'L', 5.08, 'AINM_A', '2', False),
     ('input', 'L', -5.08, 'AINP_B', '8', False),
     ('input', 'L', -10.16, 'AINM_B', '7', False),
     ('input', 'R', 10.16, 'SCLK', '12', False),
     ('input', 'R', 5.08, 'CS', '11', False),
     ('input', 'R', 0, 'SDI', '10', False),
     ('output', 'R', -5.08, 'SDO_A', '13', False),
     ('output', 'R', -10.16, 'SDO_B', '14', False),
     ('passive', 'T', -10.16, 'REFIO_A', '3', False),
     ('passive', 'T', -5.08, 'REFIO_B', '6', False),
     ('power_in', 'T', 5.08, 'AVDD', '16', False),
     ('power_in', 'T', 10.16, 'DVDD', '9', False),
     ('power_in', 'B', -7.62, 'REFGND_A', '4', False),
     ('power_in', 'B', -2.54, 'REFGND_B', '5', False),
     ('power_in', 'B', 2.54, 'GND', '15', False)],
    {'Footprint': 'Package_SO:TSSOP-16_4.4x5mm_P0.65mm', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/ads7853.pdf',
     'LCSC': 'C2861290', 'MPN': 'ADS7853IPWR'},
    'Dual simultaneous-sampling 14-bit 1 MSPS SAR ADC, SPI, TSSOP-16', 'ADC')

REF3030 = box_symbol(
    'REF3030', 'U', 15.24, 10.16,
    [('power_in', 'L', 0, 'IN', '1', False),
     ('power_out', 'R', 0, 'OUT', '2', False),
     ('power_in', 'B', 0, 'GND', '3', False)],
    {'Footprint': 'Package_TO_SOT_SMD:SOT-23-3', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/ref30.pdf',
     'LCSC': 'C38423', 'MPN': 'REF3030AIDBZR'},
    '3.0 V 0.2 % series voltage reference, 25 mA, SOT-23', 'voltage reference')

ALL = [LMG2100, AND2, INA241, INA241A2, ADS7853, REF3030, LMV7235, ADS1115, XC6206]

def write(path):
    with open(path, 'w') as f:
        f.write('(kicad_symbol_lib (version 20241209) (generator "schgen") (generator_version "9.0")\n')
        for s in ALL:
            f.write(s + '\n')
        f.write(')\n')
