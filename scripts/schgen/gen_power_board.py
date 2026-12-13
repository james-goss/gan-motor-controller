"""Draft generator for hardware/power-board (KiCad 10).

Run once to lay out sheets; after that the KiCad files are the source of truth.
"""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(__file__))
import sch, symlib
from sch import Sheet

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(REPO, 'hardware', 'power-board')
LIB = os.path.join(OUT, 'lib', 'gan_power.kicad_sym')
os.makedirs(os.path.dirname(LIB), exist_ok=True)
symlib.write(LIB)
sch.LOCAL_LIBS['gan_power'] = LIB

# ---- footprints and LCSC parts used on this board -------------------------------------
FP_0402C = 'Capacitor_SMD:C_0402_1005Metric'
FP_0603C = 'Capacitor_SMD:C_0603_1608Metric'
FP_0805C = 'Capacitor_SMD:C_0805_2012Metric'
FP_0402R = 'Resistor_SMD:R_0402_1005Metric'
FP_0603R = 'Resistor_SMD:R_0603_1608Metric'
FP_0805R = 'Resistor_SMD:R_0805_2012Metric'
FP_2512R = 'Resistor_SMD:R_2512_6332Metric'
FP_TP = 'TestPoint:TestPoint_Pad_D1.0mm'
PART = {
    'C_100n_16V_0402': dict(value='100n 16V', fp=FP_0402C, lcsc='C1525', mpn='CL05B104KO5NNNC'),
    'C_1u_25V_0402':   dict(value='1u 25V', fp=FP_0402C, lcsc='C52923', mpn='CL05A105KA5NQNC'),
    'C_100n_100V_0603': dict(value='100n 100V', fp=FP_0603C, lcsc='C5137616', mpn='FCC0603B104K101CT'),
    'C_1u_100V_0805':  dict(value='1u 100V', fp=FP_0805C, lcsc='C22392392', mpn='TCC0805X7R105K101FT'),
    'C_100p_100V_0603': dict(value='100p 100V C0G', fp=FP_0603C, lcsc='C107033', mpn='CC0603JRNPO0BN101'),
    'R_10k_0402':      dict(value='10k', fp=FP_0402R, lcsc='C25744', mpn='0402WGF1002TCE'),
    'R_10R_0603':      dict(value='10R 0.25W', fp=FP_0603R, lcsc='C510088', mpn='ESR03EZPF10R0'),
    # DC bus
    'C_4u7_100V_1210': dict(value='4.7u 100V', fp='Capacitor_SMD:C_1210_3225Metric', lcsc='C381466', mpn='FS32X475K101EGG'),
    'R_0R3_2512':      dict(value='0R3 1W', fp=FP_2512R, lcsc='C171420', mpn='WW25WR300FTL'),
    'R_1m_2512':       dict(value='1mR 3W', fp=FP_2512R, lcsc='C728297', mpn='PA2512FKE7T0R001E'),
    'R_2m_2512':       dict(value='2mR 2W', fp=FP_2512R, lcsc='C160590', mpn='RLP25FEER002'),
    # aux supplies
    'C_2u2_100V_0805': dict(value='2.2u 100V', fp=FP_0805C, lcsc='C51295056', mpn='CIA0805X7R225K101MT'),
    'C_22u_25V_0805':  dict(value='22u 25V', fp=FP_0805C, lcsc='C45783', mpn='CL21A226MAQNNNE'),
    'C_4u7_10V_0402':  dict(value='4.7u 10V', fp=FP_0402C, lcsc='C23733', mpn='CL05A475MP5NRNC'),
    'C_10u_10V_0603':  dict(value='10u 10V', fp=FP_0603C, lcsc='C19702', mpn='CL10A106KP8NNNC'),
    'C_1n_50V_0402':   dict(value='1n 50V', fp=FP_0402C, lcsc='C1523', mpn='0402B102K500NT'),
    'C_2n2_50V_0402':  dict(value='2.2n 50V', fp=FP_0402C, lcsc='C5137601', mpn='FCC0402B222K500AT'),
    'C_3n3_50V_0402':  dict(value='3.3n 50V', fp=FP_0402C, lcsc='C26404', mpn='CL05B332KB5NNNC'),
    'R_1M_0805':       dict(value='1M', fp=FP_0805R, lcsc='C17514', mpn='0805W8F1004T5E'),
    'R_100k_0805':     dict(value='100k', fp=FP_0805R, lcsc='C17407', mpn='0805W8F1003T5E'),
    'R_330k_0603':     dict(value='330k', fp=FP_0603R, lcsc='C23137', mpn='0603WAF3303T5E'),
    'R_180k_0402':     dict(value='180k', fp=FP_0402R, lcsc='C138046', mpn='RC0402FR-07180KL'),
    'R_100k_0402':     dict(value='100k', fp=FP_0402R, lcsc='C25741', mpn='0402WGF1003TCE'),
    'R_51k_0402':      dict(value='51k', fp=FP_0402R, lcsc='C25794', mpn='0402WGF5102TCE'),
    'R_43k_0402':      dict(value='43k', fp=FP_0402R, lcsc='C8329', mpn='0402WGF4302TCE'),
    'R_16k_0402':      dict(value='16k', fp=FP_0402R, lcsc='C25759', mpn='0402WGF1602TCE'),
    'R_15k_0402':      dict(value='15k', fp=FP_0402R, lcsc='C25756', mpn='0402WGF1502TCE'),
    'R_4k7_0402':      dict(value='4.7k', fp=FP_0402R, lcsc='C25900', mpn='0402WGF4701TCE'),
    'R_3k9_0402':      dict(value='3.9k', fp=FP_0402R, lcsc='C51721', mpn='0402WGF3901TCE'),
    'R_1k_0402':       dict(value='1k', fp=FP_0402R, lcsc='C11702', mpn='0402WGF1001TCE'),
    'R_100R_0402':     dict(value='100R', fp=FP_0402R, lcsc='C25076', mpn='0402WGF1000TCE'),
    'R_10R_0402':      dict(value='10R', fp=FP_0402R, lcsc='C25077', mpn='0402WGF100JTCE'),
    'C_10n_50V_0402':  dict(value='10n 50V', fp=FP_0402C, lcsc='C15195', mpn='CL05B103KB5NNNC'),
    'R_1M_0402':       dict(value='1M', fp=FP_0402R, lcsc='C26083', mpn='0402WGF1004TCE'),
    'R_33R_0402':      dict(value='33R', fp=FP_0402R, lcsc='C25105', mpn='0402WGF330JTCE'),
    'R_64k9_0402':     dict(value='64.9k', fp=FP_0402R, lcsc='C26984', mpn='0402WGF6492TCE'),
    'R_24k9_0402':     dict(value='24.9k', fp=FP_0402R, lcsc='C138027', mpn='RC0402FR-0724K9L'),
}

def V(s, kind, ref, x, ytop, **kw):
    """Vertical 2-pin passive with pin 1 at (x, ytop)."""
    return part(s, kind, ref, (x, round(ytop + 3.81, 2)), **kw)

def H(s, kind, ref, xleft, y, **kw):
    """Horizontal 2-pin passive with pin 1 at (xleft, y)."""
    return part(s, kind, ref, (round(xleft + 3.81, 2), y), rot=90, **kw)

def ic(s, name, ref, at, refpos, valpos, value=None, lib='gan_power', justify='left', **kw):
    """IC from a library, footprint/LCSC/MPN copied from the symbol."""
    lid = '%s:%s' % (lib, name)
    pr = s.libsym(lid).props
    return s.place(lid, ref, value or name, at, fp=kw.pop('fp', pr.get('Footprint', '')),
                   lcsc=kw.pop('lcsc', pr.get('LCSC', '')), mpn=kw.pop('mpn', pr.get('MPN', '')),
                   refpos=refpos, valpos=valpos, justify=justify, **kw)

def tp(s, ref, name, at, left=False):
    d = -1.27 if left else 1.27
    t_ = s.place('Connector:TestPoint', ref, name, at, fp=FP_TP, in_bom=False,
                 refpos=(at[0] + d, at[1] - 5.08), valpos=(at[0] + d, at[1] - 2.54),
                 justify='right' if left else None)
    s.junction(at)
    return t_

def notes(s, x, y, lines, step=3.81):
    s.text('Notes', (x, y), 1.524, bold=True)
    n = 0
    for i, line in enumerate(lines):
        if not line.startswith(' '):
            n += 1; line = '%d. %s' % (n, line)
        s.text(line, (x, y + 5.08 + i * step))

def part(s, kind, ref, at, rot=0, **kw):
    p = dict(PART[kind]); p.update(kw)
    v = p.pop('value')
    lib = 'Device:C' if kind.startswith('C_') else 'Device:R'
    return s.place(lib, ref, v, at, rot, **p)

# ======================================================================================
# Half-bridge sheet (used three times: phases U, V, W)
# ======================================================================================
def half_bridge():
    """Three boxes: PWM gating | GaN half-bridge | phase output.
    No wire crosses a box edge: HI, LI and SW jump between boxes as net labels."""
    s = Sheet('GaN half-bridge (one phase)', comments=('One LMG2100R044 half-bridge, used for phases U, V and W',))

    # ---------------- PWM gating box ----------------
    s.box(12.7, 33.02, 96.52, 101.6, 'PWM gating')
    GX, GY = 60.96, 73.66
    u2 = s.place('gan_power:SN74LVC2G08DCUR', 'U2', 'SN74LVC2G08', (GX, GY),
                 fp='Package_SO:VSSOP-8_2.3x2mm_P0.5mm', lcsc='C91875', mpn='SN74LVC2G08DCUR',
                 refpos=(GX - 7.62, GY - 13.97), valpos=(GX + 2.54, GY + 15.24), justify='left')
    # supply, with its decoupling cap beside the VCC pin
    vcc2, gnd2 = u2.pin('VCC'), u2.pin('GND')
    s.wire(vcc2, (GX, vcc2[1] - 12.7)); s.power('+3V3', (GX, vcc2[1] - 12.7))
    jy = vcc2[1] - 10.16
    c8 = part(s, 'C_100n_16V_0402', 'C8', (GX + 10.16, jy + 3.81))
    s.wire((GX, jy), c8.pin(1)); s.junction((GX, jy))
    s.power('GND', c8.pin(2)); s.power('GND', gnd2)
    # inputs from the board-to-board connector
    LX, RX, EX, HX = 27.94, 33.02, 43.18, 40.64
    a1, a2, b1, b2 = u2.pin('1A'), u2.pin('1B'), u2.pin('2A'), u2.pin('2B')
    hy = a1[1] - 7.62
    s.hlabel('PWM_H', (LX, hy), 'input'); s.wire((LX, hy), (HX, hy), (HX, a1[1]), a1)
    s.hlabel('PWM_L', (LX, b2[1]), 'input'); s.wire((LX, b2[1]), b2)
    r1 = part(s, 'R_10k_0402', 'R1', (RX, hy + 3.81)); s.junction(r1.pin(1)); s.power('GND', r1.pin(2))
    r2 = part(s, 'R_10k_0402', 'R2', (RX, b2[1] + 3.81)); s.junction(r2.pin(1)); s.power('GND', r2.pin(2))
    s.wire(a2, (EX, a2[1]), (EX, b1[1]), b1)
    s.hlabel('GATE_EN', (LX, GY), 'input'); s.wire((LX, GY), (EX, GY)); s.junction((EX, GY))
    # outputs leave the box as net labels, with test points
    for pin, name, tp in (('1Y', 'HI', 'TP1'), ('2Y', 'LI', 'TP2')):
        o = u2.pin(pin)
        s.wire(o, (88.9, o[1])); s.label(name, (88.9, o[1]))
        t_ = s.place('Connector:TestPoint', tp, name, (81.28, o[1]), fp=FP_TP, in_bom=False,
                     refpos=(82.55, o[1] - 5.08), valpos=(82.55, o[1] - 2.54))
        s.junction(t_.pin(1))

    # ---------------- GaN half-bridge box ----------------
    s.box(99.06, 33.02, 256.54, 96.52, 'GaN half-bridge')
    X, Y = 162.56, 66.04
    u1 = s.place('gan_power:LMG2100R044', 'U1', 'LMG2100R044', (X, Y),
                 fp='gan_power:TI_VQFN-17_RAR0017A', lcsc='C22453052', mpn='LMG2100R044RARR',
                 refpos=(X - 10.16, Y - 16.51), valpos=(X - 10.16, Y - 13.97))
    HI, LI, VCC, AGND = u1.pin('HI'), u1.pin('LI'), u1.pin('VCC'), u1.pin('AGND')
    VIN, HB, HS, SW, PGND = u1.pin('VIN'), u1.pin('HB'), u1.pin('HS'), u1.pin('SW'), u1.pin('6')
    s.wire((106.68, HI[1]), HI); s.label('HI', (106.68, HI[1]))
    s.wire((106.68, LI[1]), LI); s.label('LI', (106.68, LI[1]))
    # driver supply: VCC decoupling right at the pins, returned to AGND (Kelvin)
    mid = (VCC[1] + AGND[1]) / 2
    c1 = part(s, 'C_100n_16V_0402', 'C1', (134.62, mid))
    c2 = part(s, 'C_1u_25V_0402', 'C2', (121.92, mid))
    s.wire(VCC, (114.3, VCC[1])); s.power('+5V', (114.3, VCC[1]))
    for c in (c1, c2):
        s.junction(c.pin(1)); s.junction(c.pin(2))
    s.wire(AGND, (114.3, AGND[1]))
    nt = s.place('Device:NetTie_2', 'NT1', 'AGND-GND', (111.76, AGND[1]),
                 fp='NetTie:NetTie-2_SMD_Pad0.5mm', in_bom=False, hide_val=True,
                 refpos=(111.76, AGND[1] - 2.54), valpos=(111.76, AGND[1] + 2.54))
    s.wire(nt.pin(1), (nt.pin(1)[0], AGND[1] + 2.54))
    s.power('GND', (nt.pin(1)[0], AGND[1] + 2.54))
    # bootstrap
    c3 = part(s, 'C_100n_16V_0402', 'C3', (HB[0] + 7.62, (HB[1] + HS[1]) / 2))
    s.wire(HB, c3.pin(1)); s.wire(HS, c3.pin(2))
    # local bus decoupling at VIN/PGND (hot loop: top layer, next to U1)
    xs = [VIN[0] + 25.4 + 10.16 * i for i in range(5)]
    kinds = ['C_100n_100V_0603', 'C_100n_100V_0603', 'C_1u_100V_0805', 'C_4u7_100V_1210', 'C_4u7_100V_1210']
    vbus_x = xs[-1] + 7.62
    s.wire(VIN, (vbus_x, VIN[1])); s.power('VBUS', (vbus_x, VIN[1]))
    for i, (x, k) in enumerate(zip(xs, kinds)):
        c = part(s, k, 'C%d' % ((4, 5, 6, 9, 10)[i]), (x, VIN[1] + 3.81), value=('100n', '100n', '1u', '4.7u', '4.7u')[i])
        s.junction(c.pin(1)); s.power('GND', c.pin(2))
    s.power('GND', PGND)
    s.wire(SW, (SW[0] + 17.78, SW[1])); s.label('PHASE', (SW[0] + 17.78, SW[1]))

    # ---------------- phase output box ----------------
    s.box(152.4, 101.6, 259.08, 139.7, 'Phase output')
    oy, ox = 116.84, 241.3
    s.label('PHASE', (160.02, oy)); s.wire((160.02, oy), (ox, oy))
    s.hlabel('PHASE', (ox, oy), 'passive', rot=0)
    sx = 190.5
    r3 = part(s, 'R_10R_0603', 'R3', (sx, oy + 3.81), dnp=True)
    c7 = part(s, 'C_100p_100V_0603', 'C7', (sx, oy + 11.43), dnp=True)
    s.junction(r3.pin(1)); s.wire(r3.pin(2), c7.pin(1)); s.power('GND', c7.pin(2))
    tp3 = s.place('Connector:TestPoint', 'TP3', 'SW', (215.9, oy), fp=FP_TP, in_bom=False,
                  refpos=(217.17, oy - 5.08), valpos=(217.17, oy - 2.54))
    s.junction(tp3.pin(1))

    # ---------------- notes ----------------
    s.text('Notes', (17.78, 121.92), 1.524, bold=True)
    notes = [
        'Both FETs are off whenever GATE_EN is low. The LMG2100 has no shoot-through interlock,',
        '   so dead time comes from the FPGA. GATE_EN is pulled down on the protection sheet.',
        'Refs below are phase U (1xx). Phase V is 2xx and phase W is 3xx.',
        'U102 is a dual AND gate: HI = PWM_H AND GATE_EN, LI = PWM_L AND GATE_EN.',
        'C104 to C106 close the hot loop: top layer, right at U101 VIN/PGND (BOOSTXL-LMG2100-MD).',
        '   C109/C110 (2 x 4.7 uF) are this phase\'s share of the DC link, after the bus shunt.',
        'C101, C102, C103 sit right at their pins. C101/C102 return to AGND, which meets GND only at NT101.',
        'R101/R102 keep the PWM inputs low when the ribbon is unplugged.',
        'Not 0402, for voltage: C104/C105/C107 0603 100 V, C106 0805 100 V, C109/C110 1210 100 V.',
        '   R103 is 0603 for power (about 50 mW at 48 V, 200 kHz).',
        'R103/C107 snubber is DNP: fit only if switch-node ringing needs it (tune on the bench).',
    ]
    n = 0
    for i, line in enumerate(notes):
        if not line.startswith(' '):
            n += 1; line = '%d. %s' % (n, line)
        s.text(line, (17.78, 127 + i * 3.81))
    return s


# ======================================================================================
# Power input and DC bus (refs 4xx)
# ======================================================================================
def dc_bus():
    s = Sheet('Power input and DC bus', comments=('XT60 input, TVS, bulk and input capacitors, DC-link current sense',))
    Y = 60.96

    # ---------------- power input ----------------
    s.box(12.7, 33.02, 96.52, 96.52, 'Power input')
    j1 = s.place('Connector:Conn_01x02_Pin', 'J1', 'XT60PW-M', (22.86, Y),
                 fp='Connector_AMASS:AMASS_XT60PW-M_1x02_P7.20mm_Horizontal', lcsc='C98732', mpn='XT60PW-M',
                 refpos=(22.86, Y - 3.81), valpos=(22.86, Y + 6.35))
    p1, p2 = j1.pin(1), j1.pin(2)
    s.wire(p1, (86.36, Y)); s.label('VBUS_IN', (86.36, Y))
    gx = 33.02
    s.wire(p2, (gx, p2[1]), (gx, 73.66)); s.power('GND', (gx, 73.66))
    s.junction((gx, 68.58)); s.wire((gx, 68.58), (38.1, 68.58)); s.flag((38.1, 68.58), rot=270, hide_val=True)
    d1 = s.place('Device:D_Zener', 'D1', 'SMCJ48A', (55.88, 67.31), rot=270, fp='Diode_SMD:D_SMC',
                 lcsc='C2990100', mpn='SMCJ48A', refpos=(58.42, 66.04), valpos=(58.42, 68.58), justify='left')
    s.wire(d1.pin('K'), (55.88, Y)); s.junction((55.88, Y)); s.power('GND', d1.pin('A'))
    cb = s.place('Device:C_Polarized', 'C13', '100u 100V', (71.12, Y + 3.81),
                 fp='Capacitor_THT:CP_Radial_D10.0mm_P5.00mm', lcsc='C106679', mpn='ERS1KM101G16OT',
                 refpos=(73.66, Y + 2.54), valpos=(73.66, Y + 5.08), justify='left')
    s.junction(cb.pin(1)); s.power('GND', cb.pin(2))

    # ---------------- DC link ----------------
    s.box(101.6, 33.02, 195.58, 96.52, 'Input capacitors (6 x 4.7 uF 100 V)')
    s.label('VBUS_IN', (104.14, Y))
    xs = [119.38 + 12.7 * i for i in range(6)]
    s.wire((104.14, Y), (xs[-1], Y))
    n = 1
    for yy in (Y,):
        for x in xs:
            c = V(s, 'C_4u7_100V_1210', 'C%d' % n, x, yy, value='4.7u'); n += 1
            if x != xs[-1]: s.junction(c.pin(1))
            s.power('GND', c.pin(2))

    # ---------------- DC-link current sense ----------------
    s.box(12.7, 101.6, 132.08, 167.64, 'DC-link current sense (high side)')
    RY = 116.84
    s.label('VBUS_IN', (20.32, RY))
    r2 = part(s, 'R_1m_2512', 'R2', (50.8, RY), rot=90)
    s.wire((20.32, RY), r2.pin(1)); s.wire(r2.pin(2), (114.3, RY))
    A, B = 40.64, 60.96
    s.junction((A, RY)); s.junction((B, RY))
    s.power('VBUS', (104.14, RY)); s.junction((104.14, RY)); s.junction((114.3, RY)); s.wire((114.3, RY), (116.84, RY)); s.hlabel('VBUS', (116.84, RY), 'output', rot=0); s.flag((114.3, RY), hide_val=True)
    u = ic(s, 'INA241A3', 'U1', (83.82, 147.32), refpos=(93.98, 157.48), valpos=(93.98, 160.02))
    s.wire((A, RY), (A, u.pin('IN+')[1]), u.pin('IN+'))
    s.wire((B, RY), (B, u.pin('IN-')[1]), u.pin('IN-'))
    vs = u.pin('VS')
    s.wire(vs, (vs[0], 127.0)); s.power('+3V3', (vs[0], 127.0))
    s.junction((vs[0], 129.54)); c13 = V(s, 'C_100n_16V_0402', 'C14', 96.52, 129.54)
    s.wire((vs[0], 129.54), c13.pin(1)); s.power('GND', c13.pin(2))
    g, r2p, r1p = u.pin('GND'), u.pin('REF2'), u.pin('REF1')
    s.wire(g, r1p); s.junction(r2p); s.power('GND', r2p)
    s.junction(u.pin('RSVD'))   # pin 4 reserved: tied to GND by the REF/GND line, per datasheet
    o = u.pin('OUT')
    s.wire(o, (106.68, o[1])); s.hlabel('I_BUS', (106.68, o[1]), 'output', rot=0)
    tp(s, 'TP1', 'I_BUS', (100.33, o[1]))

    notes(s, 220.98, 38.1, [
        'Fuse and e-stop sit on the supply lead,',
        '   not on this board.',
        'D401 (SMCJ48A) clamps surges at about',
        '   77 V, below the 85 V rating of the',
        '   buck and 100 V of the GaN stages.',
        'C413 (100 uF electrolytic) damps the',
        '   ringing between the supply leads and',
        '   the ceramic DC link. Its ESR is the',
        '   damping, so use a standard (not',
        '   low-ESR polymer) part.',
        'C401-C406 sit before the shunt. Each',
        '   half-bridge has 2 x 4.7 uF more (C109/',
        '   C110 etc.) after it, so bridge ripple',
        '   does not flow through R402.',
        'R402 (1 mOhm, high side) and U401',
        '   (gain 50) give 50 mV/A on I_BUS. The',
        '   protection sheet trips at about 26 A.',
        'Route IN+ and IN- as a Kelvin pair',
        '   from the R402 pads.',
        'Not 0402 here, for voltage or power:',
        '   C401-C406 1210 100 V, R402 2512,',
        '   C413 radial 10 mm (through hole).',
        'Refs on this sheet are 4xx.',
    ])
    return s

# ======================================================================================
# Aux supplies (refs 5xx)
# ======================================================================================
def aux():
    s = Sheet('Aux supplies', comments=('VBUS to +5V buck (LMR38010), +5V to +3V3 LDO, power LED',))

    # ---------------- 5 V buck ----------------
    s.box(12.7, 33.02, 218.44, 116.84, '5 V buck converter (LMR38010, up to 1 A)')
    u = ic(s, 'LMR38010', 'U1', (101.6, 71.12), refpos=(93.98, 50.8), valpos=(93.98, 53.34))
    VIN, EN, RT = u.pin('VIN'), u.pin('EN'), u.pin('RT/SYNC')
    BOOT, SW, FB, GND, PG = u.pin('BOOT'), u.pin('SW'), u.pin('FB'), u.pin('GND'), u.pin('PG')
    # input: ceramic caps right at VIN, EN tied to VIN (no external UVLO)
    s.hlabel('VBUS', (22.86, VIN[1]), 'input'); s.wire((22.86, VIN[1]), VIN)
    for i, (x, k) in enumerate(zip((27.94, 45.72), ('C_4u7_100V_1210', 'C_100n_100V_0603'))):
        c = V(s, k, 'C%d' % (i + 1), x, VIN[1]); s.junction(c.pin(1)); s.power('GND', c.pin(2))
    s.junction((76.2, VIN[1])); s.wire((76.2, VIN[1]), (76.2, EN[1]), EN)
    # switching frequency: 64.9k gives 400 kHz
    s.wire(RT, (66.04, RT[1])); rt = V(s, 'R_64k9_0402', 'R1', 66.04, RT[1],
                                       refpos=(63.5, RT[1] + 2.54), valpos=(63.5, RT[1] + 5.08), justify='right')
    s.power('GND', rt.pin(2))
    s.power('GND', GND)
    # bootstrap and inductor
    cb = V(s, 'C_100n_16V_0402', 'C3', 119.38, BOOT[1])
    s.wire(BOOT, cb.pin(1)); s.junction(cb.pin(2))
    l1 = s.place('Device:L', 'L1', '33u', (137.16, SW[1]), rot=90, fp='Inductor_SMD:L_7.3x7.3_H3.5',
                 lcsc='C207844', mpn='SLO0630H330MTT')
    s.wire(SW, l1.pin(1))
    VO = 210.82
    s.wire(l1.pin(2), (VO, SW[1]))
    # feedback divider (100k / 24.9k with the 1 V reference gives 5.02 V)
    FX = 147.32
    rf1 = V(s, 'R_100k_0402', 'R2', FX, SW[1]); s.junction(rf1.pin(1))
    rf2 = V(s, 'R_24k9_0402', 'R3', FX, rf1.pin(2)[1]); s.junction(rf2.pin(1))
    s.wire(FB, (116.84, FB[1]), (116.84, rf1.pin(2)[1]), rf1.pin(2)); s.power('GND', rf2.pin(2))
    # output caps
    for i, x in enumerate((160.02, 175.26, 190.5)):
        c = V(s, 'C_22u_25V_0805', 'C%d' % (4 + i), x, SW[1]); s.junction(c.pin(1)); s.power('GND', c.pin(2))
    s.junction((203.2, SW[1])); s.flag((203.2, SW[1]), hide_val=True); s.power('+5V', (VO, SW[1]))
    # power good to a test point
    PY = 101.6
    s.wire(PG, (PG[0], PY), (127.0, PY))
    tp(s, 'TP1', 'PG', (116.84, PY))
    rpg = V(s, 'R_100k_0402', 'R4', 127.0, PY - 7.62); s.power('+3V3', rpg.pin(1))

    # ---------------- 3.3 V LDO ----------------
    s.box(12.7, 121.92, 101.6, 165.1, '3.3 V LDO (logic supply)')
    LY = 139.7
    u2 = ic(s, 'XC6206P332MR', 'U2', (55.88, LY), refpos=(50.8, 129.54), valpos=(50.8, 132.08))
    s.power('+5V', (25.4, LY)); s.wire((25.4, LY), u2.pin('VIN'))
    c9 = V(s, 'C_1u_25V_0402', 'C7', 35.56, LY); s.junction(c9.pin(1)); s.power('GND', c9.pin(2))
    s.wire(u2.pin('VOUT'), (88.9, LY)); s.power('+3V3', (88.9, LY))
    c10 = V(s, 'C_1u_25V_0402', 'C8', 76.2, LY); s.junction(c10.pin(1)); s.power('GND', c10.pin(2))
    s.power('GND', u2.pin('GND'))

    # ---------------- power LED ----------------
    s.box(104.14, 121.92, 152.4, 165.1, 'Power LED')
    s.power('+5V', (116.84, 132.08))
    r8 = V(s, 'R_1k_0402', 'R5', 116.84, 132.08)
    d1 = s.place('Device:LED', 'D1', 'green', (116.84, 143.51), rot=90, fp='LED_SMD:LED_0402_1005Metric',
                 lcsc='C965793', mpn='XL-1005UGC', refpos=(119.38, 142.24), valpos=(119.38, 144.78), justify='left')
    s.wire(r8.pin(2), d1.pin('A')); s.power('GND', d1.pin('K'))

    notes(s, 157.48, 127.0, [
        'Values follow the 5 V, 400 kHz design example in the LMR38010 datasheet (TI WEBENCH',
        '   uses the same equations): R501 64.9k sets 400 kHz, L501 33 uH, C504-C506 3 x 22 uF.',
        'R502/R503 (100k/24.9k, 1 V reference) set +5V to 5.02 V. LMG2100 VCC needs 4.75-5.25 V.',
        'Internal compensation, so no ripple-injection or on-time parts. EN is tied to VIN.',
        'U501 is rated 80 V (85 V absolute). D401 clamps surges at about 77 V.',
        '+5V feeds the gate drivers, the AMC1306 supplies and the control board (ribbon pins 33-39).',
        'Not 0402 here: C501 1210 and C502 0603 (100 V), C504-C506 22 uF 0805.',
        '   L501 footprint is the 7.3 mm generic: check it fits SLO0630H.',
        'Refs on this sheet are 5xx.',
    ])
    return s

# ======================================================================================
# Current sensing and motor output (A3, refs 6xx)
# ======================================================================================
def current_sense():
    s = Sheet('Current sensing and motor output',
              comments=('Phase U/V shunts with isolated AMC3306M05 (built-in isolated supply), motor terminal',))

    def phase(oy, ph, b, sd):
        s.box(12.7, oy, 213.36, oy + 60.96, 'Phase %s current (2 mOhm shunt, isolated modulator)' % ph)
        Ux, Uy = 116.84, oy + 27.94
        LX, RX = Ux - 20.32, Ux + 20.32
        u = ic(s, 'AMC3306M05', 'U%d' % (b + 1), (Ux, Uy), refpos=(Ux - 15.24, Uy - 24.13), valpos=(Ux - 15.24, Uy - 21.59))
        pin = u.pin
        yDO, yHI, yHO = pin('DCDC_OUT')[1], pin('HLDO_IN')[1], pin('HLDO_OUT')[1]
        yHG, yINN, yINP = pin('HGND')[1], pin('INN')[1], pin('INP')[1]
        RY = Uy + 25.4
        B, A = 40.64, 53.34           # shunt nodes: B = motor side (INN, HGND), A = phase side (INP)
        # ---- high side: shunt, RC filter, HGND return ----
        sh = H(s, 'R_2m_2512', 'R%d' % (b + 1), 43.18, RY)
        s.wire((27.94, RY), sh.pin(1)); s.label('MOTOR_%s' % ph, (27.94, RY), rot=180)
        s.wire(sh.pin(2), (60.96, RY)); s.hlabel('PHASE_%s' % ph, (60.96, RY), 'passive', rot=0)
        s.junction((B, RY)); s.junction((A, RY))
        rn = H(s, 'R_10R_0402', 'R%d' % (b + 3), 66.04, yINN, refpos=(69.85, yINN - 2.54), valpos=(69.85, yINN + 2.54))
        rp = H(s, 'R_10R_0402', 'R%d' % (b + 4), 66.04, yINP, refpos=(69.85, yINP - 2.54), valpos=(69.85, yINP + 2.54))
        s.wire((B, RY), (B, yHG), (LX, yHG))                      # HGND straight to the shunt terminal
        s.junction((B, yINN)); s.wire((B, yINN), rn.pin(1)); s.wire(rn.pin(2), pin('INN'))
        s.wire((A, RY), (A, yINP), rp.pin(1)); s.wire(rp.pin(2), pin('INP'))
        cf = V(s, 'C_10n_50V_0402', 'C%d' % (b + 5), 86.36, yINN, refpos=(88.9, yINN + 2.54), valpos=(88.9, yINN + 5.08))
        s.junction(cf.pin(1)); s.junction(cf.pin(2))
        s.wire(pin('DCDC_HGND'), pin('HGND')); s.junction((LX, yHG))
        # DC/DC output -> high-side LDO, 1 nF close + 1 uF
        s.wire(pin('DCDC_OUT'), pin('HLDO_IN'))
        s.wire(pin('DCDC_OUT'), (50.8, yDO))
        c1 = V(s, 'C_1u_25V_0402', 'C%d' % (b + 1), 50.8, yDO, refpos=(48.26, yDO + 2.54), valpos=(48.26, yDO + 5.08), justify='right')
        c2 = V(s, 'C_1n_50V_0402', 'C%d' % (b + 2), 58.42, yDO)
        s.junction(c2.pin(1))
        # HLDO output: 1 nF close + 100 nF
        s.wire(pin('HLDO_OUT'), (73.66, yHO))
        c3 = V(s, 'C_100n_16V_0402', 'C%d' % (b + 3), 73.66, yHO, refpos=(71.12, yHO + 2.54), valpos=(71.12, yHO + 5.08), justify='right')
        c4 = V(s, 'C_1n_50V_0402', 'C%d' % (b + 4), 81.28, yHO)
        s.junction(c4.pin(1))
        for c in (c1, c2, c3, c4):
            x, y = c.pin(2); s.wire((x, y), (x, yHG)); s.junction((x, yHG))
        s.junction((B, yHG))
        # ---- low side ----
        yVDD, yLO, yDI = pin('VDD')[1], pin('LDO_OUT')[1], pin('DCDC_IN')[1]
        yDCG, yCK, yDOUT = pin('DCDC_GND')[1], pin('CLKIN')[1], pin('DOUT')[1]
        s.wire(pin('LDO_OUT'), pin('DCDC_IN'))
        s.wire(pin('DCDC_IN'), (RX + 5.08, yDI))
        c6 = V(s, 'C_100n_16V_0402', 'C%d' % (b + 6), RX + 5.08, yDI)
        s.wire(pin('GND'), pin('DCDC_GND'))
        s.wire(c6.pin(2), (RX + 5.08, yDCG), pin('DCDC_GND')); s.power('GND', (RX + 5.08, yDCG))
        s.noconn(pin('DIAG'))
        s.wire(pin('VDD'), (RX + 45.72, yVDD)); s.power('+3V3', (RX + 45.72, yVDD))
        c7 = V(s, 'C_1n_50V_0402', 'C%d' % (b + 7), RX + 22.86, yVDD)
        c8 = V(s, 'C_1u_25V_0402', 'C%d' % (b + 8), RX + 35.56, yVDD)
        for c in (c7, c8):
            s.junction(c.pin(1)); s.power('GND', c.pin(2))
        s.wire(pin('CLKIN'), (RX + 38.1, yCK)); s.hlabel('SD_CLK', (RX + 38.1, yCK), 'input', rot=0)
        rd = H(s, 'R_33R_0402', 'R%d' % (b + 2), RX + 8.89, yDOUT, refpos=(RX + 12.7, yDOUT + 2.54), valpos=(RX + 12.7, yDOUT + 5.08))
        s.wire(pin('DOUT'), rd.pin(1)); s.wire(rd.pin(2), (RX + 38.1, yDOUT))
        s.hlabel(sd, (RX + 38.1, yDOUT), 'output', rot=0)

    phase(25.4, 'U', 0, 'SD_IU')
    phase(91.44, 'V', 10, 'SD_IV')

    # ---------------- motor output ----------------
    s.box(218.44, 25.4, 284.48, 86.36, 'Motor output')
    j = s.place('Connector_Generic:Conn_01x03', 'J1', 'KF128-5.08-3P', (269.24, 55.88),
                fp='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal',
                lcsc='C474953', mpn='KF128-5.08-3P-AA', refpos=(266.7, 49.53), valpos=(266.7, 63.5), justify='left')
    for pin, name in ((1, 'MOTOR_U'), (2, 'MOTOR_V')):
        p = j.pin(pin); s.wire((233.68, p[1]), p); s.label(name, (233.68, p[1]))
    p = j.pin(3); s.wire((236.22, p[1]), p); s.hlabel('PHASE_W', (236.22, p[1]), 'passive')
    s.text('Phase W has no shunt: iW = -(iU + iV)', (223.52, 76.2))

    notes(s, 12.7, 162.56, [
        'Phases U and V use 2 mOhm shunts (R601, R611) and AMC3306M05',
        '   (+/-50 mV, so +/-25 A full scale). Phase W is -(iU + iV).',
        'The AMC3306 makes its own isolated high-side supply. HGND runs',
        '   on its own trace to the motor side of the shunt (datasheet 9).',
        '10 R + 10 R + 10 nF input filter, about 800 kHz.',
        'Keep the isolation gap under U601 and U611 clear.',
        'SD_CLK (5 to 21 MHz) comes from the FPGA. DOUT returns via 33 R.',
    ], step=3.3)
    for k, line in enumerate([
        '8. Passives are 0402 except R601/R611 (2512).',
        '9. VDD is +3V3 (40 mA max each). DIAG unused.',
        '10. AMC3306M05: LCSC had about 4 on 13 Dec',
        '    2026. Source from DigiKey and consign',
        '    to JLC, or wait for LCSC restock.',
        '11. Bus voltage is on the protections sheet.',
        '12. Refs on this sheet are 6xx.']):
        s.text(line, (111.76, 167.64 + k * 3.3))
    return s

# ======================================================================================
# Protections (refs 7xx)
# ======================================================================================
def protections():
    s = Sheet('Protections and monitoring', paper='A3', comments=('Bus overcurrent and overvoltage cut-offs, gate enable, temperature, bus V/I ADC',))

    # ---------------- overcurrent comparator ----------------
    s.box(12.7, 33.02, 137.16, 101.6, 'Bus overcurrent cut-off')
    u1 = ic(s, 'LMV7235', 'U1', (109.22, 66.04), refpos=(116.84, 72.39), valpos=(116.84, 74.93))
    inn, inp, out = u1.pin('IN-'), u1.pin('IN+'), u1.pin('OUT')
    s.hlabel('I_BUS', (25.4, inn[1]), 'input')
    r1 = H(s, 'R_100R_0402', 'R1', 34.29, inn[1])
    s.wire((25.4, inn[1]), r1.pin(1)); s.wire(r1.pin(2), inn)
    c1 = V(s, 'C_1n_50V_0402', 'C1', 48.26, inn[1]); s.junction(c1.pin(1)); s.power('GND', c1.pin(2))
    s.power('+3V3', (60.96, inp[1]))
    r2 = H(s, 'R_15k_0402', 'R2', 64.77, inp[1])
    s.wire((60.96, inp[1]), r2.pin(1)); s.wire(r2.pin(2), inp)
    r3 = V(s, 'R_10k_0402', 'R3', 76.2, inp[1]); s.junction(r3.pin(1)); s.power('GND', r3.pin(2))
    c2 = V(s, 'C_100n_16V_0402', 'C2', 86.36, inp[1], refpos=(83.82, inp[1] - 5.08), valpos=(83.82, inp[1] - 2.54)); s.junction(c2.pin(1)); s.power('GND', c2.pin(2))
    vp = u1.pin('V+')
    s.wire(vp, (vp[0], 45.72)); s.power('+3V3', (vp[0], 45.72))
    s.junction((vp[0], 48.26)); c3 = V(s, 'C_100n_16V_0402', 'C3', 119.38, 48.26)
    s.wire((vp[0], 48.26), c3.pin(1)); s.power('GND', c3.pin(2))
    s.power('GND', u1.pin('V-'))
    s.wire(out, (127.0, out[1])); s.label('GATE_EN', (127.0, out[1]))
    # hysteresis: about 20 mV (0.4 A) so U701 does not chatter at the trip point
    s.junction((91.44, inp[1])); s.wire((91.44, inp[1]), (91.44, 91.44))
    r13 = H(s, 'R_1M_0402', 'R13', 91.44, 91.44, refpos=(95.25, 87.63), valpos=(95.25, 95.25))
    s.wire(r13.pin(2), (111.76, 91.44)); s.label('GATE_EN', (111.76, 91.44))

    # ---------------- overvoltage comparator ----------------
    s.box(12.7, 167.64, 147.32, 236.22, 'Bus overvoltage cut-off (about 56 V)')
    OY = 133.35
    u4 = ic(s, 'LMV7235', 'U4', (119.38, 66.04 + OY), refpos=(127.0, 72.39 + OY), valpos=(127.0, 74.93 + OY))
    inn, inp, out = u4.pin('IN-'), u4.pin('IN+'), u4.pin('OUT')
    # IN-: VBUS / 42.3 through its own divider (the ADS1115 divider stays separate)
    s.power('VBUS', (20.32, inn[1]))
    ra = H(s, 'R_330k_0603', 'R14', 22.86, inn[1]); rb = H(s, 'R_330k_0603', 'R15', 35.56, inn[1])
    s.wire((20.32, inn[1]), ra.pin(1)); s.wire(ra.pin(2), rb.pin(1)); s.wire(rb.pin(2), inn)
    rc = V(s, 'R_16k_0402', 'R16', 50.8, inn[1], refpos=(48.26, inn[1] + 2.54), valpos=(48.26, inn[1] + 5.08), justify='right'); s.junction(rc.pin(1)); s.power('GND', rc.pin(2))
    c7 = V(s, 'C_1n_50V_0402', 'C7', 58.42, inn[1]); s.junction(c7.pin(1)); s.power('GND', c7.pin(2))
    # IN+: same 1.32 V reference as the overcurrent trip, with its own hysteresis
    s.power('+3V3', (76.2, inp[1]))
    r17 = H(s, 'R_15k_0402', 'R17', 78.74, inp[1])
    s.wire((76.2, inp[1]), r17.pin(1)); s.wire(r17.pin(2), inp)
    r18 = V(s, 'R_10k_0402', 'R18', 88.9, inp[1]); s.junction(r18.pin(1)); s.power('GND', r18.pin(2))
    c8 = V(s, 'C_100n_16V_0402', 'C8', 99.06, inp[1], refpos=(96.52, inp[1] - 5.08), valpos=(96.52, inp[1] - 2.54)); s.junction(c8.pin(1)); s.power('GND', c8.pin(2))
    s.junction((104.14, inp[1])); s.wire((104.14, inp[1]), (104.14, inp[1] + 20.32))
    r19 = H(s, 'R_1M_0402', 'R19', 104.14, inp[1] + 20.32, refpos=(107.95, inp[1] + 16.51), valpos=(107.95, inp[1] + 24.13))
    s.wire(r19.pin(2), (124.46, inp[1] + 20.32)); s.label('GATE_EN', (124.46, inp[1] + 20.32))
    vp = u4.pin('V+')
    s.wire(vp, (vp[0], 45.72 + OY)); s.power('+3V3', (vp[0], 45.72 + OY))
    s.junction((vp[0], 48.26 + OY)); c9 = V(s, 'C_100n_16V_0402', 'C9', 129.54, 48.26 + OY)
    s.wire((vp[0], 48.26 + OY), c9.pin(1)); s.power('GND', c9.pin(2))
    s.power('GND', u4.pin('V-'))
    s.wire(out, (137.16, out[1])); s.label('GATE_EN', (137.16, out[1]))

    # ---------------- gate enable ----------------
    s.box(139.7, 33.02, 218.44, 101.6, 'Gate enable')
    GY = 66.04
    s.hlabel('GATE_EN_IN', (154.94, GY), 'input')
    r4 = H(s, 'R_1k_0402', 'R4', 157.48, GY)
    s.wire((154.94, GY), r4.pin(1)); s.wire(r4.pin(2), (203.2, GY))
    s.hlabel('GATE_EN', (203.2, GY), 'output', rot=0)
    s.label('GATE_EN', (162.56, 50.8)); s.wire((162.56, 50.8), (170.18, 50.8), (170.18, GY)); s.junction((170.18, GY))
    r5 = V(s, 'R_10k_0402', 'R5', 177.8, GY); s.junction(r5.pin(1)); s.power('GND', r5.pin(2))
    FY = 86.36
    s.junction((185.42, GY)); r6 = H(s, 'R_33R_0402', 'R6', 187.96, FY)
    s.wire((185.42, GY), (185.42, FY), r6.pin(1)); s.wire(r6.pin(2), (203.2, FY))
    s.hlabel('FAULT_n', (203.2, FY), 'output', rot=0)
    tp(s, 'TP1', 'GATE_EN', (195.58, GY))

    # ---------------- temperature ----------------
    s.box(12.7, 106.68, 137.16, 160.02, 'Board temperature')
    u4 = ic(s, 'LM75B', 'U2', (88.9, 134.62), refpos=(99.06, 139.7), valpos=(99.06, 142.24), value='LM75BD')
    sda, scl = u4.pin('SDA'), u4.pin('SCL')
    s.hlabel('SDA', (45.72, sda[1]), 'bidirectional'); s.wire((45.72, sda[1]), sda)
    r7 = V(s, 'R_4k7_0402', 'R8', 63.5, sda[1] - 7.62); s.power('+3V3', r7.pin(1)); s.junction(r7.pin(2))
    s.hlabel('SCL', (25.4, scl[1]), 'bidirectional'); s.wire((25.4, scl[1]), scl)
    r6b = V(s, 'R_4k7_0402', 'R7', 33.02, scl[1] - 7.62, refpos=(30.48, scl[1] - 5.08), valpos=(30.48, scl[1] - 2.54), justify='right')
    s.power('+3V3', r6b.pin(1)); s.junction(r6b.pin(2))
    a0, a1, a2 = u4.pin('A0'), u4.pin('A1'), u4.pin('A2')
    for p in (a0, a1, a2):
        s.wire(p, (71.12, p[1]))
    s.wire((71.12, a0[1]), (71.12, a2[1] + 5.08)); s.junction((71.12, a1[1])); s.junction((71.12, a2[1]))
    s.power('GND', (71.12, a2[1] + 5.08))
    v4 = u4.pin('VCC')
    s.wire(v4, (v4[0], 114.3)); s.power('+3V3', (v4[0], 114.3))
    s.junction((v4[0], 116.84)); c4 = V(s, 'C_100n_16V_0402', 'C4', 106.68, 116.84)
    s.wire((v4[0], 116.84), c4.pin(1)); s.power('GND', c4.pin(2))
    s.power('GND', u4.pin('GND'))
    s.noconn(u4.pin('OS'))

    # ---------------- bus voltage and current ADC ----------------
    s.box(139.7, 106.68, 284.48, 160.02, 'Bus voltage and current (I2C ADC)')
    u3 = ic(s, 'ADS1115', 'U3', (195.58, 137.16), refpos=(203.2, 153.67), valpos=(203.2, 156.21))
    for n in ('SDA', 'SCL'):
        pp = u3.pin(n); s.wire((160.02, pp[1]), pp); s.hlabel(n, (160.02, pp[1]), 'bidirectional')
    ad, sc = u3.pin('ADDR'), u3.pin('SCL')
    s.wire(ad, (172.72, ad[1]), (172.72, sc[1])); s.junction((172.72, sc[1]))
    s.noconn(u3.pin('ALERT/RDY'))
    vd = u3.pin('VDD')
    s.wire(vd, (vd[0], 114.3)); s.power('+3V3', (vd[0], 114.3))
    s.junction((vd[0], 116.84))
    c5 = H(s, 'C_100n_16V_0402', 'C5', 200.66, 116.84, refpos=(204.47, 110.49), valpos=(204.47, 113.03))
    s.wire((vd[0], 116.84), c5.pin(1)); s.power('GND', c5.pin(2))
    s.power('GND', u3.pin('GND'))
    # AIN0: DC-link current (same I_BUS as the comparator)
    a0 = u3.pin('AIN0'); s.wire(a0, (218.44, a0[1])); s.hlabel('I_BUS', (218.44, a0[1]), 'input', rot=0)
    s.noconn(u3.pin('AIN1')); s.noconn(u3.pin('AIN2'))
    # AIN3: VBUS divider, 3 x 330k over 43k (48 V -> 2.0 V, 77 V clamp -> 3.2 V)
    a3 = u3.pin('AIN3'); AY = a3[1]
    s.wire(a3, (241.3, AY))
    rb = V(s, 'R_43k_0402', 'R12', 233.68, AY); s.junction(rb.pin(1)); s.power('GND', rb.pin(2))
    cf = V(s, 'C_100n_16V_0402', 'C6', 218.44, AY); s.junction(cf.pin(1)); s.power('GND', cf.pin(2))
    xs = (241.3, 254.0, 266.7)
    for k, x in enumerate(xs):
        r = H(s, 'R_330k_0603', 'R%d' % (9 + k), x, AY, refpos=(x + 3.81, AY - 5.08), valpos=(x + 3.81, AY - 2.54))
        if k < 2: s.wire(r.pin(2), (xs[k + 1], AY))
        else: s.wire(r.pin(2), (279.4, AY)); s.power('VBUS', (279.4, AY))

    notes(s, 287.02, 38.1, [
        'U701 trips when I_BUS (50 mV/A)',
        '   passes 1.32 V (R702/R703), about',
        '   26 A. Its open-drain output pulls',
        '   GATE_EN low within about 100 ns.',
        'R713 gives about 0.4 A hysteresis so',
        '   the trip does not chatter at 26 A.',
        'U704 pulls GATE_EN low when VBUS',
        '   passes about 56 V (R714-R716 vs the',
        '   1.32 V reference). R719 gives about',
        '   0.8 V hysteresis. 56 V sits above a',
        '   full 13S pack (54.6 V) and well under',
        '   the 85 V buck and 93 V GaN ratings.',
        'The FPGA latches the fault: it sees',
        '   FAULT_n low while it drives',
        '   GATE_EN_IN high, and must drop',
        '   GATE_EN_IN within 1 us.',
        'R705 keeps the gates off when the',
        '   ribbon is unplugged.',
        'U702 at I2C 0x48, U703 at 0x4B',
        '   (ADDR to SCL). R707/R708 are the',
        '   I2C pull-ups for the ribbon.',
        'U703 reads I_BUS (AIN0) and VBUS',
        '   (AIN3, 1/24) at up to 860 Hz.',
        'Not 0402: R709-R711 and R714/R715',
        '   0603 for voltage.',
    ], step=3.3)
    return s

# ======================================================================================
# Board-to-board connector (refs 8xx)
# ======================================================================================
PWM_BUS = 'PWM{UH UL VH VL WH WL}'
PWM_MEMBERS = ['UH', 'UL', 'VH', 'VL', 'WH', 'WL']

def board_to_board():
    s = Sheet('Board-to-board connector', comments=('2x20 ribbon to the FPGA control board; every even pin is GND',))
    s.box(63.5, 40.64, 190.5, 132.08, '2x20 ribbon to the control board')
    j = s.place('Connector_Generic:Conn_02x20_Odd_Even', 'J1', 'Ribbon 2x20', (152.4, 88.9),
                fp='Connector_IDC:IDC-Header_2x20_P2.54mm_Vertical', lcsc='C5156665', mpn='DC3-2.54-40PAS',
                refpos=(152.4, 62.23), valpos=(152.4, 118.11), justify=None)
    odd = lambda k: j.pin(2 * k + 1)
    even = lambda k: j.pin(2 * k + 2)
    BX = 116.84
    # PWM bus, pins 1-11
    for k, m in enumerate(PWM_MEMBERS):
        p = odd(k)
        s.wire((BX + 2.54, p[1]), p); s.bus_entry((BX, p[1] - 2.54))
        s.label('PWM.%s' % m, (121.92, p[1]))
    s.bus((BX, odd(5)[1] - 2.54), (BX, 55.88), (99.06, 55.88))
    s.hlabel(PWM_BUS, (99.06, 55.88), 'output')
    # other signals, pins 13-27
    sigs = [('GATE_EN_IN', 'output'), ('FAULT_n', 'input'), ('SD_CLK', 'output'), ('SD_IU', 'input'),
            ('SD_IV', 'input'), (None, None), ('SCL', 'bidirectional'), ('SDA', 'bidirectional')]
    for i, (n, shape) in enumerate(sigs):
        p = odd(6 + i)
        if n is None: s.noconn(p); continue
        s.wire((101.6, p[1]), p); s.hlabel(n, (101.6, p[1]), shape)
    s.noconn(odd(14)); s.noconn(odd(15))
    # +5V, pins 33-39
    for k in range(16, 20):
        p = odd(k); s.wire(p, (142.24, p[1]))
        if k > 16: s.junction((142.24, p[1]))
    s.wire((142.24, odd(16)[1]), (142.24, 121.92), (129.54, 121.92)); s.power('+5V', (129.54, 121.92))
    # GND on every even pin
    for k in range(20):
        p = even(k); s.wire(p, (165.1, p[1]))
        if k > 0: s.junction((165.1, p[1]))
    s.wire((165.1, even(0)[1]), (165.1, 119.38)); s.power('GND', (165.1, 119.38))

    s.box(63.5, 137.16, 152.4, 165.1, 'Mounting holes (M3)')
    for i in range(4):
        x = 76.2 + 20.32 * i
        s.place('Mechanical:MountingHole', 'H%d' % (i + 1), 'M3', (x, 152.4), fp='MountingHole:MountingHole_3.2mm_M3',
                in_bom=False, refpos=(x - 2.54, 147.32), valpos=(x - 2.54, 157.48), justify='left')

    s.box(193.04, 119.38, 281.94, 162.56, 'Test points')
    tps = [('VBUS', 'pwr', 208.28, 137.16), ('+5V', 'pwr', 226.06, 137.16), ('+3V3', 'pwr', 243.84, 137.16),
           ('GND', 'pwr', 261.62, 137.16), ('SD_CLK', 'sig', 208.28, 154.94), ('SD_IU', 'sig', 231.14, 154.94),
           ('SD_IV', 'sig', 254.0, 154.94)]
    for k, (net, kind, x, y) in enumerate(tps):
        tp(s, 'TP%d' % (k + 1), net, (x, y), left=True)
        s.wire((x, y), (x + 5.08, y))
        if kind == 'pwr': s.power(net, (x + 5.08, y))
        else: s.label(net, (x + 5.08, y))
    notes(s, 195.58, 45.72, [
        'Odd pins: 1-11 PWM UH, UL, VH, VL,',
        '   WH, WL; 13 GATE_EN_IN; 15 FAULT_n;',
        '   17 SD_CLK; 19 SD_IU; 21 SD_IV;',
        '   25 SCL; 27 SDA; 23, 29 and 31',
        '   spare; 33-39 +5V.',
        'Every even pin is GND, so each signal',
        '   has its own return wire.',
        '+5V flows from this board (U501) to',
        '   the control board.',
        'The six PWM lines leave as one bus',
        '   and fan out on the root sheet.',
        'J801 had low LCSC stock (120) on',
        '   13 Dec 2026. Any shrouded 2x20',
        '   2.54 mm header fits.',
        'TP801 to TP807 are the spec\'s scope',
        '   points. TP804 takes a scope spring.',
        'Refs on this sheet are 8xx.',
    ])
    return s

# ======================================================================================
# Root sheet
# ======================================================================================
def renum(k):
    """Sheet-local ref (C3, TP1, #PWR004) -> instance ref (C103 / C203 / C303)."""
    import re
    def f(ref):
        m = re.match(r'(#?[A-Z]+)(\d+)$', ref)
        return '%s%d%02d' % (m.group(1), k, int(m.group(2)))
    return f

def root():
    r = Sheet('GaN power board (single axis)', comments=(
        'Rev A: 3 x LMG2100R044, AMC1306 phase current, 48 V rated, 24 V / 10 A tests.',))
    subs = {}   # file -> list of (path, ref fn)
    def add(file, name, at, size, pins, page, k):
        su, locs = r.sheet(file, name, at, size, pins, str(page))
        subs.setdefault(file, []).append(('/%s/%s' % (r.uuid, su), renum(k)))
        return locs

    # board-to-board, left column
    b2b = add('board-to-board.kicad_sch', 'Board-to-board connector', (20.32, 30.48), (38.1, 132.08),
              [(PWM_BUS, 'output', 'right', 2.54),
               ('SD_CLK', 'output', 'right', 91.44), ('SD_IU', 'input', 'right', 96.52),
               ('SD_IV', 'input', 'right', 101.6),
               ('GATE_EN_IN', 'output', 'right', 111.76), ('FAULT_n', 'input', 'right', 116.84),
               ('SCL', 'bidirectional', 'right', 121.92), ('SDA', 'bidirectional', 'right', 127.0)], 2, 8)
    # PWM bus down to the three half-bridges
    BX = 88.9
    px, py = b2b[PWM_BUS]
    hb_pins = [('PWM_H', 'input', 'left', 5.08), ('PWM_L', 'input', 'left', 10.16),
               ('GATE_EN', 'input', 'left', 15.24), ('PHASE', 'passive', 'right', 10.16)]
    last = None
    for i, ph in enumerate('UVW'):
        x, y = 109.22, 30.48 + i * 33.02
        locs = add('half-bridge.kicad_sch', 'Phase %s half-bridge' % ph, (x, y), (40.64, 20.32), hb_pins, 3 + i, i + 1)
        for pin, m in (('PWM_H', ph + 'H'), ('PWM_L', ph + 'L')):
            lx, ly = locs[pin]
            r.bus_entry((BX, ly - 2.54)); r.wire((BX + 2.54, ly), (lx, ly)); r.label('PWM.%s' % m, (93.98, ly))
            last = ly
        lx, ly = locs['GATE_EN']
        r.wire((96.52, ly), (lx, ly)); r.label('GATE_EN', (96.52, ly))
        lx, ly = locs['PHASE']
        r.wire((lx, ly), (180.34, ly)); r.label('PHASE_%s' % ph, (157.48, ly))
    r.bus((px, py), (BX, py), (BX, last - 2.54))

    # current sensing, right of the half-bridges
    cs = add('current-sense.kicad_sch', 'Current sensing and motor output', (180.34, 30.48), (45.72, 106.68),
             [('PHASE_U', 'passive', 'left', 10.16), ('PHASE_V', 'passive', 'left', 43.18),
              ('PHASE_W', 'passive', 'left', 76.2), ('SD_CLK', 'input', 'left', 91.44),
              ('SD_IU', 'output', 'left', 96.52), ('SD_IV', 'output', 'left', 101.6)], 6, 6)
    for n in ('SD_CLK', 'SD_IU', 'SD_IV'):
        r.wire(b2b[n], cs[n])

    # protections, below the half-bridges, wired straight to the connector sheet
    pr = add('protections.kicad_sch', 'Protections and monitoring', (109.22, 137.16), (40.64, 25.4),
             [('GATE_EN_IN', 'input', 'left', 5.08), ('FAULT_n', 'output', 'left', 10.16),
              ('SCL', 'bidirectional', 'left', 15.24), ('SDA', 'bidirectional', 'left', 20.32),
              ('GATE_EN', 'output', 'right', 5.08), ('I_BUS', 'input', 'right', 15.24)], 7, 7)
    for n in ('GATE_EN_IN', 'FAULT_n', 'SCL', 'SDA'):
        r.wire(b2b[n], pr[n])
    x, y = pr['GATE_EN']; r.wire((x, y), (162.56, y)); r.label('GATE_EN', (162.56, y))

    dc = add('dc-bus.kicad_sch', 'Power input (XT60) and DC bus', (180.34, 142.24), (40.64, 20.32),
             [('I_BUS', 'output', 'left', 10.16), ('VBUS', 'output', 'right', 10.16)], 8, 4)
    r.wire(pr['I_BUS'], dc['I_BUS'])
    ax = add('aux-supplies.kicad_sch', 'Aux supplies (+5V, +3V3)', (231.14, 142.24), (40.64, 20.32),
             [('VBUS', 'input', 'left', 10.16)], 9, 5)
    r.wire(dc['VBUS'], ax['VBUS'])
    r.text('Aux supplies turn VBUS into +5V and +3V3. Power rails (VBUS, +5V, +3V3, GND) reach every sheet as', (20.32, 172.72))
    r.text('power symbols. GATE_EN uses a label because it fans out to all three half-bridges.', (20.32, 176.53))
    return r, subs

def main():
    sheets = {
        'half-bridge.kicad_sch': half_bridge(),
        'dc-bus.kicad_sch': dc_bus(),
        'aux-supplies.kicad_sch': aux(),
        'current-sense.kicad_sch': current_sense(),
        'protections.kicad_sch': protections(),
        'board-to-board.kicad_sch': board_to_board(),
    }
    rt, subs = root()
    rt.write(os.path.join(OUT, 'power-board.kicad_sch'), [('/' + rt.uuid, lambda r: r)])
    for f, sh in sheets.items():
        sh.write(os.path.join(OUT, f), subs[f])
    pro = os.path.join(OUT, 'power-board.kicad_pro')
    if not os.path.exists(pro):
        json.dump({"meta": {"filename": "power-board.kicad_pro", "version": 3},
                   "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
                   "sheets": [[rt.uuid, "Root"]], "text_variables": {}}, open(pro, 'w'), indent=2)
    open(os.path.join(OUT, 'sym-lib-table'), 'w').write(
        '(sym_lib_table\n  (version 7)\n  (lib (name "gan_power")(type "KiCad")(uri "${KIPRJMOD}/lib/gan_power.kicad_sym")(options "")(descr "Project symbols"))\n)\n')
    print('written', OUT)

main()
