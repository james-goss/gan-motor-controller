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
    'R_33R_0402':      dict(value='33R', fp=FP_0402R, lcsc='C25105', mpn='0402WGF330JTCE'),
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
    xs = [VIN[0] + 25.4 + 17.78 * i for i in range(3)]
    kinds = ['C_100n_100V_0603', 'C_100n_100V_0603', 'C_1u_100V_0805']
    vbus_x = xs[-1] + 10.16
    s.wire(VIN, (vbus_x, VIN[1])); s.power('VBUS', (vbus_x, VIN[1]))
    for i, (x, k) in enumerate(zip(xs, kinds)):
        c = part(s, k, 'C%d' % (4 + i), (x, VIN[1] + 3.81))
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
        'U2 is a dual AND gate: HI = PWM_H AND GATE_EN, LI = PWM_L AND GATE_EN.',
        'C4 to C6 close the hot loop: top layer, right at U1 VIN/PGND (BOOSTXL-LMG2100-MD layout).',
        'C1, C2 and C3 sit right at their pins. C1/C2 return to AGND, which meets GND only at NT1.',
        'R1/R2 keep the PWM inputs low when the ribbon is unplugged.',
        'Passives are 0402 unless they see the 48 V bus: C4/C5/C7 are 0603 100 V, C6 is 0805 (no 1 uF 100 V 0603),',
        '   R3 is 0603 for power (about 50 mW at 48 V, 200 kHz).',
        'R3/C7 snubber is DNP: fit only if switch-node ringing needs it (tune on the bench).',
        'Refs: phase U = 1xx, V = 2xx, W = 3xx.',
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
    s = Sheet('Power input and DC bus', comments=('XT60 input, TVS, input filter, ceramic DC link and DC-link current sense',))
    Y = 60.96

    # ---------------- power input ----------------
    s.box(12.7, 33.02, 66.04, 96.52, 'Power input')
    j1 = s.place('Connector:Conn_01x02_Pin', 'J1', 'XT60PW-M', (22.86, Y),
                 fp='Connector_AMASS:AMASS_XT60PW-M_1x02_P7.20mm_Horizontal', lcsc='C98732', mpn='XT60PW-M',
                 refpos=(22.86, Y - 3.81), valpos=(22.86, Y + 6.35))
    p1, p2 = j1.pin(1), j1.pin(2)
    s.wire(p1, (60.96, Y)); s.label('VIN', (60.96, Y))
    gx = 33.02
    s.wire(p2, (gx, p2[1]), (gx, 73.66)); s.power('GND', (gx, 73.66))
    s.junction((gx, 68.58)); s.wire((gx, 68.58), (38.1, 68.58)); s.flag((38.1, 68.58), rot=270, hide_val=True)
    d1 = s.place('Device:D_Zener', 'D1', 'SMCJ54A', (48.26, 67.31), rot=270, fp='Diode_SMD:D_SMC',
                 lcsc='C720068', mpn='SMCJ54A', refpos=(50.8, 66.04), valpos=(50.8, 68.58), justify='left')
    s.wire(d1.pin('K'), (48.26, Y)); s.junction((48.26, Y)); s.power('GND', d1.pin('A'))

    # ---------------- input filter ----------------
    s.box(68.58, 33.02, 119.38, 96.52, 'Input filter')
    s.label('VIN', (73.66, Y))
    l1 = s.place('Device:L', 'L1', '2.2u 30A', (93.98, Y), rot=90, fp='gan_power:L_TDK_B82559A',
                 lcsc='C2045602', mpn='B82559A4222A016')
    r1 = part(s, 'R_0R3_2512', 'R1', (93.98, 50.8), rot=90)
    s.wire((73.66, Y), l1.pin(1)); s.junction((83.82, Y)); s.wire((83.82, Y), (83.82, 50.8), r1.pin(1))
    s.wire(l1.pin(2), (109.22, Y)); s.label('VBUS_IN', (109.22, Y))
    s.junction((104.14, Y)); s.wire(r1.pin(2), (104.14, 50.8), (104.14, Y))

    # ---------------- DC link ----------------
    s.box(121.92, 33.02, 215.9, 96.52, 'DC-link capacitors (12 x 4.7 uF 100 V)')
    s.label('VBUS_IN', (124.46, Y))
    xs = [139.7 + 12.7 * i for i in range(6)]
    Y2 = 81.28
    s.wire((124.46, Y), (xs[-1], Y)); s.junction((134.62, Y)); s.wire((134.62, Y), (134.62, Y2), (xs[-1], Y2))
    n = 1
    for yy in (Y, Y2):
        for x in xs:
            c = V(s, 'C_4u7_100V_1210', 'C%d' % n, x, yy, value='4.7u'); n += 1
            if x != xs[-1]: s.junction(c.pin(1))
            s.power('GND', c.pin(2))

    # ---------------- DC-link current sense ----------------
    s.box(68.58, 101.6, 175.26, 167.64, 'DC-link current sense (high side)')
    RY = 116.84
    s.label('VBUS_IN', (76.2, RY))
    r2 = part(s, 'R_1m_2512', 'R2', (106.68, RY), rot=90)
    s.wire((76.2, RY), r2.pin(1)); s.wire(r2.pin(2), (170.18, RY))
    A, B = 96.52, 116.84
    s.junction((A, RY)); s.junction((B, RY))
    s.power('VBUS', (160.02, RY)); s.junction((160.02, RY)); s.flag((170.18, RY))
    u = ic(s, 'INA241A3', 'U1', (139.7, 147.32), refpos=(149.86, 157.48), valpos=(149.86, 160.02))
    s.wire((A, RY), (A, u.pin('IN+')[1]), u.pin('IN+'))
    s.wire((B, RY), (B, u.pin('IN-')[1]), u.pin('IN-'))
    vs = u.pin('VS')
    s.wire(vs, (vs[0], 127.0)); s.power('+3V3', (vs[0], 127.0))
    s.junction((vs[0], 129.54)); c13 = V(s, 'C_100n_16V_0402', 'C13', 152.4, 129.54)
    s.wire((vs[0], 129.54), c13.pin(1)); s.power('GND', c13.pin(2))
    g, r2p, r1p = u.pin('GND'), u.pin('REF2'), u.pin('REF1')
    s.wire(g, r1p); s.junction(r2p); s.power('GND', r2p)
    o = u.pin('OUT')
    s.wire(o, (162.56, o[1])); s.hlabel('I_BUS', (162.56, o[1]), 'output', rot=0)
    tp(s, 'TP1', 'I_BUS', (156.21, o[1]))

    notes(s, 220.98, 38.1, [
        'Fuse and e-stop sit on the supply lead,',
        '   not on this board.',
        'D401 clamps surges at 87 V, below the',
        '   100 V rating of the GaN stages.',
        'R401 across L401 damps the input LC',
        '   resonance with the ceramic DC link.',
        'C401-C412 sit next to the bridges. About',
        '   half their capacitance is left at 48 V.',
        'R402 (1 mOhm, high side) and U401',
        '   (gain 50) give 50 mV/A on I_BUS. The',
        '   protection sheet trips at about 26 A.',
        'Route IN+ and IN- as a Kelvin pair',
        '   from the R402 pads.',
        'Not 0402 here, for voltage or power:',
        '   C401-C412 1210 100 V, R401/R402 2512.',
        'Refs on this sheet are 4xx.',
    ])
    return s

# ======================================================================================
# Aux supplies (refs 5xx)
# ======================================================================================
def aux():
    s = Sheet('Aux supplies', comments=('VBUS to +5V buck (LM5164), +5V to +3V3 LDO, power LED',))

    # ---------------- 5 V buck ----------------
    s.box(12.7, 33.02, 205.74, 116.84, '5 V buck converter (LM5164, up to 1 A)')
    u = ic(s, 'LM5164', 'U1', (101.6, 71.12), refpos=(93.98, 51.44), valpos=(93.98, 53.98))
    VIN, EN, RON = u.pin('VIN'), u.pin('EN/UVLO'), u.pin('RON')
    BST, SW, FB, GND, PG = u.pin('BST'), u.pin('SW'), u.pin('FB'), u.pin('GND'), u.pin('PGOOD')
    # input
    s.power('VBUS', (17.78, VIN[1])); s.wire((17.78, VIN[1]), VIN)
    for i, (x, k) in enumerate(zip((22.86, 38.1, 53.34), ('C_2u2_100V_0805', 'C_1u_100V_0805', 'C_100n_100V_0603'))):
        c = V(s, k, 'C%d' % (i + 1), x, VIN[1]); s.junction(c.pin(1)); s.power('GND', c.pin(2))
    # UVLO divider and on-time resistor
    ru1 = V(s, 'R_1M_0805', 'R1', 68.58, VIN[1]); s.junction(ru1.pin(1))
    ru2 = V(s, 'R_180k_0402', 'R2', 68.58, EN[1]); s.junction(ru2.pin(1))
    s.wire(ru1.pin(2), EN); s.power('GND', ru2.pin(2))
    s.wire(RON, (81.28, RON[1])); ron = V(s, 'R_43k_0402', 'R3', 81.28, RON[1]); s.power('GND', ron.pin(2))
    s.power('GND', GND)
    # bootstrap and switch node
    cb = V(s, 'C_2n2_50V_0402', 'C4', 119.38, BST[1])
    s.wire(BST, cb.pin(1)); s.junction(cb.pin(2))
    l1 = s.place('Device:L', 'L1', '33u 2A', (137.16, SW[1]), rot=90, fp='Inductor_SMD:L_7.3x7.3_H3.5',
                 lcsc='C207844', mpn='SLO0630H330MTT')
    s.wire(SW, l1.pin(1)); s.junction((127.0, SW[1]))
    VO = 198.12
    s.wire(l1.pin(2), (VO, SW[1]))
    s.junction((147.32, SW[1])); s.junction((152.4, SW[1]))
    # type-3 ripple injection across L1
    RR = 86.36
    above = lambda x: dict(refpos=(x, RR - 6.35), valpos=(x, RR - 3.81))
    ra = H(s, 'R_100k_0805', 'R4', 127.0, RR, **above(130.81))
    ca = H(s, 'C_3n3_50V_0402', 'C5', 137.16, RR, **above(140.97))
    s.wire((127.0, SW[1]), ra.pin(1)); s.wire(ra.pin(2), ca.pin(1)); s.junction((135.89, RR))
    s.wire(ca.pin(2), (147.32, RR), (147.32, SW[1]))
    cbb = V(s, 'C_1n_50V_0402', 'C6', 135.89, RR, refpos=(133.35, 88.9), valpos=(133.35, 91.44), justify='right')
    # feedback divider
    FBY = 93.98
    s.wire(FB, (116.84, FB[1]), (116.84, FBY), (152.4, FBY)); s.junction((135.89, FBY))
    s.wire((152.4, SW[1]), (152.4, RR))
    rf1 = V(s, 'R_51k_0402', 'R5', 152.4, RR); rf2 = V(s, 'R_16k_0402', 'R6', 152.4, FBY)
    s.junction((152.4, FBY)); s.power('GND', rf2.pin(2))
    # output
    for i, x in enumerate((165.1, 180.34)):
        c = V(s, 'C_22u_25V_0805', 'C%d' % (7 + i), x, SW[1]); s.junction(c.pin(1)); s.power('GND', c.pin(2))
    s.junction((190.5, SW[1])); s.flag((190.5, SW[1])); s.power('+5V', (VO, SW[1]))
    # power good
    PY = 109.22
    s.wire(PG, (PG[0], PY), (127.0, PY))
    tp(s, 'TP1', 'PGOOD', (114.3, PY))
    rpg = V(s, 'R_100k_0402', 'R7', 127.0, PY - 7.62); s.power('+3V3', rpg.pin(1))

    # ---------------- 3.3 V LDO ----------------
    s.box(12.7, 121.92, 101.6, 165.1, '3.3 V LDO (logic supply)')
    LY = 139.7
    u2 = ic(s, 'XC6206P332MR', 'U2', (55.88, LY), refpos=(50.8, 129.54), valpos=(50.8, 132.08))
    s.power('+5V', (25.4, LY)); s.wire((25.4, LY), u2.pin('VIN'))
    c9 = V(s, 'C_1u_25V_0402', 'C9', 35.56, LY); s.junction(c9.pin(1)); s.power('GND', c9.pin(2))
    s.wire(u2.pin('VOUT'), (88.9, LY)); s.power('+3V3', (88.9, LY))
    c10 = V(s, 'C_1u_25V_0402', 'C10', 76.2, LY); s.junction(c10.pin(1)); s.power('GND', c10.pin(2))
    s.power('GND', u2.pin('GND'))

    # ---------------- power LED ----------------
    s.box(104.14, 121.92, 152.4, 165.1, 'Power LED')
    s.power('+5V', (116.84, 132.08))
    r8 = V(s, 'R_1k_0402', 'R8', 116.84, 132.08)
    d1 = s.place('Device:LED', 'D1', 'green', (116.84, 143.51), rot=90, fp='LED_SMD:LED_0402_1005Metric',
                 lcsc='C965793', mpn='XL-1005UGC', refpos=(119.38, 142.24), valpos=(119.38, 144.78), justify='left')
    s.wire(r8.pin(2), d1.pin('A')); s.power('GND', d1.pin('K'))

    notes(s, 157.48, 127.0, [
        'U501 switches at about 290 kHz (R503 43k) and starts above about 9.8 V (R501/R502).',
        'R505/R506 (51k/16k) set +5V to 5.03 V. The LMG2100 VCC needs 4.75 to 5.25 V.',
        'R504/C505/C506 inject ripple for the ceramic output caps (type 3). These values are',
        '   first guesses: check them against the LM5164 datasheet and tune on the bench.',
        '+5V feeds the gate drivers, the AMC1306 supplies and the control board (ribbon pins 33-39).',
        'Not 0402 here: C501-C503 100 V (0805/0603), R501 and R504 0805 for 48 V,',
        '   C507/C508 22 uF 0805. L501 footprint is the 7.3 mm generic: check it fits SLO0630H.',
        'Refs on this sheet are 5xx.',
    ])
    return s

# ======================================================================================
# Current sensing and motor output (A3, refs 6xx)
# ======================================================================================
def _amc_channel(s, oy, title, amc, b, inputs):
    """One AMC1306 channel. Lines on the isolated side: AV (AVDD), AG (AGND), AN, AP."""
    Ux, Uy = 147.32, oy + 27.94
    LX, RX = Ux - 15.24, Ux + 15.24
    AV, AG, AN, AP = Uy - 10.16, Uy - 2.54, Uy + 5.08, Uy + 10.16
    u = ic(s, amc, 'U%d' % (b + 1), (Ux, Uy), refpos=(Ux - 10.16, Uy - 16.51), valpos=(Ux - 10.16, Uy - 13.97))
    # AVDD decoupling right at the pins
    ca = V(s, 'C_100n_16V_0402', 'C%d' % (b + 4), LX - 2.54, AV, refpos=(LX - 5.08, AV + 2.54),
           valpos=(LX - 5.08, AV + 5.08), justify='right')
    s.junction(ca.pin(1)); s.junction(ca.pin(2))
    inputs(u, LX, AV, AG, AN, AP)
    # digital side
    s.wire(u.pin('DVDD'), (RX + 27.94, AV)); s.power('+3V3', (RX + 27.94, AV))
    c5 = V(s, 'C_100n_16V_0402', 'C%d' % (b + 5), RX + 5.08, AV)
    c6 = V(s, 'C_1u_25V_0402', 'C%d' % (b + 6), RX + 20.32, AV)
    s.junction(c5.pin(1)); s.junction(c6.pin(1))
    s.wire(u.pin('DGND'), c6.pin(2)); s.junction(c5.pin(2)); s.power('GND', c6.pin(2))
    s.wire(u.pin('CLKIN'), (RX + 38.1, AN)); s.hlabel('SD_CLK', (RX + 38.1, AN), 'input', rot=0)
    rd = H(s, 'R_33R_0402', 'R%d' % (b + 2), RX + 8.89, AP, refpos=(RX + 12.7, AP + 2.54), valpos=(RX + 12.7, AP + 5.08))
    s.wire(u.pin('DOUT'), rd.pin(1)); s.wire(rd.pin(2), (RX + 38.1, AP))
    return u, LX, RX, AV, AG, AN, AP

def current_sense():
    s = Sheet('Current sensing and motor output', paper='A3',
              comments=('Phase U/V shunts with isolated AMC1306M05, bus voltage with AMC1306M25, motor terminal',))

    def phase(oy, ph, b, sd):
        s.box(12.7, oy, 213.36, oy + 60.96, 'Phase %s current (2 mOhm shunt, isolated modulator)' % ph)
        def inputs(u, LX, AV, AG, AN, AP):
            RY = AP + 12.7
            A, B = LX - 7.62, LX - 22.86
            sh = part(s, 'R_2m_2512', 'R%d' % (b + 1), (LX - 15.24, RY), rot=90)
            s.wire((B - 12.7, RY), sh.pin(1)); s.label('MOTOR_%s' % ph, (B - 12.7, RY), rot=180)
            s.wire(sh.pin(2), (LX + 2.54, RY)); s.hlabel('PHASE_%s' % ph, (LX + 2.54, RY), 'passive', rot=0)
            s.junction((A, RY)); s.junction((B, RY))
            s.wire((A, RY), (A, AP), u.pin('AINP'))
            s.wire((B, RY), (B, AG)); s.junction((B, AN)); s.wire((B, AN), u.pin('AINN'))
            # isolated supply: +5V -> B0505S -> HT7533 -> AVDD, all returned to the motor side (AG line)
            Hx = LX - 45.72
            ht = ic(s, 'HT7533-1', 'U%d' % (b + 2), (Hx, AV + 1.27), refpos=(Hx - 7.62, AV - 6.35), valpos=(Hx - 7.62, AV - 3.81))
            Bx = LX - 83.82
            ps = ic(s, 'B0505S-1WR3', 'PS%d' % (b + 1), (Bx, AV + 3.81), refpos=(Bx - 7.62, AV - 6.35), valpos=(Bx - 7.62, AV - 3.81))
            cin = V(s, 'C_4u7_10V_0402', 'C%d' % (b + 1), LX - 101.6, AV, refpos=(LX - 104.14, AV + 2.54),
                    valpos=(LX - 104.14, AV + 5.08), justify='right')
            s.power('+5V', (LX - 106.68, AV)); s.wire((LX - 106.68, AV), ps.pin('Vin')); s.junction(cin.pin(1))
            s.wire(ps.pin('GND'), cin.pin(2)); s.power('GND', cin.pin(2))
            cb = V(s, 'C_4u7_10V_0402', 'C%d' % (b + 2), LX - 66.04, AV)
            ch = V(s, 'C_10u_10V_0603', 'C%d' % (b + 3), LX - 27.94, AV)
            s.wire(ps.pin('+Vo'), ht.pin('VIN')); s.junction(cb.pin(1))
            s.wire(ht.pin('VOUT'), u.pin('AVDD')); s.junction(ch.pin(1))
            s.wire(ps.pin('0V'), u.pin('AGND'))
            for p in (cb.pin(2), ht.pin('GND'), ch.pin(2), (B, AG)):
                s.junction(p)
        _amc_channel(s, oy, '', 'AMC1306M05', b, inputs)
        # output label
        s.hlabel(sd, (147.32 + 15.24 + 38.1, oy + 27.94 + 10.16), 'output', rot=0)

    phase(25.4, 'U', 0, 'SD_IU')
    phase(91.44, 'V', 10, 'SD_IV')

    # ---------------- bus voltage ----------------
    oy = 157.48
    s.box(12.7, oy, 213.36, oy + 58.42, 'Bus voltage (divider into AMC1306M25)')
    def vin(u, LX, AV, AG, AN, AP):
        s.power('+5V', (LX - 12.7, AV)); s.wire((LX - 12.7, AV), u.pin('AVDD'))
        s.power('GND', (LX - 12.7, AG)); s.wire((LX - 12.7, AG), u.pin('AGND'))
        s.wire(u.pin('AINN'), (LX - 2.54, AN), (LX - 2.54, AG))
        Dx = LX - 30.48
        top = AP - 27.94
        s.power('VBUS', (Dx, top))
        ra = V(s, 'R_330k_0603', 'R23', Dx, top)
        rb = V(s, 'R_330k_0603', 'R24', Dx, top + 10.16)
        rc = V(s, 'R_330k_0603', 'R25', Dx, top + 20.32)
        s.wire(ra.pin(2), rb.pin(1)); s.wire(rb.pin(2), rc.pin(1))
        s.wire(rc.pin(2), u.pin('AINP')); s.junction((Dx, AP))
        rd = V(s, 'R_3k9_0402', 'R26', Dx, AP); s.power('GND', rd.pin(2))
        cf = V(s, 'C_1n_50V_0402', 'C21', Dx + 10.16, AP); s.junction(cf.pin(1)); s.power('GND', cf.pin(2))
    _amc_channel(s, oy + 5.08, '', 'AMC1306M25', 20, vin)
    s.hlabel('SD_VBUS', (147.32 + 15.24 + 38.1, oy + 5.08 + 27.94 + 10.16), 'output', rot=0)

    # ---------------- motor output ----------------
    s.box(218.44, 25.4, 289.56, 86.36, 'Motor output')
    j = s.place('Connector_Generic:Conn_01x03', 'J1', 'KF128-5.08-3P', (269.24, 55.88),
                fp='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal',
                lcsc='C474953', mpn='KF128-5.08-3P-AA', refpos=(266.7, 49.53), valpos=(266.7, 63.5), justify='left')
    for pin, name in ((1, 'MOTOR_U'), (2, 'MOTOR_V')):
        p = j.pin(pin); s.wire((233.68, p[1]), p); s.label(name, (233.68, p[1]))
    p = j.pin(3); s.wire((236.22, p[1]), p); s.hlabel('PHASE_W', (236.22, p[1]), 'passive')
    s.text('Phase W has no shunt: iW = -(iU + iV)', (223.52, 76.2))

    notes(s, 218.44, 99.06, [
        'Phases U and V are measured with 2 mOhm shunts (R601, R611) and AMC1306M05',
        '   (+/-50 mV, so +/-25 A full scale). Phase W is worked out as -(iU + iV).',
        'Each AMC1306 high side floats on its motor terminal. It is supplied by a B0505S',
        '   isolated converter and an HT7533 LDO. AGND, AINN and the converter 0V all join',
        '   the motor side of the shunt, so MOTOR_U / MOTOR_V is also that channel ground.',
        'Keep the isolation gap under U601, U611, U621, PS601 and PS611 free of copper.',
        'The B0505S wants about 10 % load (20 mA) to regulate; the HT7533 holds AVDD at',
        '   3.3 V either way. Check the B0505S pinout and footprint before layout.',
        'Bus voltage: R623-R625 (3 x 330k, 0603 for voltage) and R626 3.9k scale 48 V to',
        '   about 160 mV, inside the +/-250 mV range of the AMC1306M25. Its 22k input',
        '   resistance sits across R626, so calibrate the gain in the FPGA.',
        'SD_CLK (5 to 21 MHz) comes from the FPGA. DOUT goes back through 33 R.',
        'Passives are 0402 except R601/R611 (2512 shunts), C603/C613 (10 uF 0603) and',
        '   R623-R625 (0603 for voltage).',
        'AMC1306M05 showed no LCSC stock on 13 Dec 2026: order it early.',
        'Refs on this sheet are 6xx.',
    ])
    return s

# ======================================================================================
# Protections (refs 7xx)
# ======================================================================================
def protections():
    s = Sheet('Protections', comments=('DC-link overcurrent trip and latch, gate enable, board temperature',))

    # ---------------- overcurrent comparator ----------------
    s.box(12.7, 33.02, 137.16, 101.6, 'Bus overcurrent trip')
    u1 = ic(s, 'TLV3201', 'U1', (109.22, 66.04), refpos=(116.84, 72.39), valpos=(116.84, 74.93))
    inn, inp, out = u1.pin('IN-'), u1.pin('IN+'), u1.pin('OUT')
    s.hlabel('I_BUS', (25.4, inn[1]), 'input')
    r1 = H(s, 'R_100R_0402', 'R1', 34.29, inn[1])
    s.wire((25.4, inn[1]), r1.pin(1)); s.wire(r1.pin(2), inn)
    c1 = V(s, 'C_1n_50V_0402', 'C1', 48.26, inn[1]); s.junction(c1.pin(1)); s.power('GND', c1.pin(2))
    s.power('+3V3', (60.96, inp[1]))
    r2 = H(s, 'R_15k_0402', 'R2', 64.77, inp[1])
    s.wire((60.96, inp[1]), r2.pin(1)); s.wire(r2.pin(2), inp)
    r3 = V(s, 'R_10k_0402', 'R3', 76.2, inp[1]); s.junction(r3.pin(1)); s.power('GND', r3.pin(2))
    c2 = V(s, 'C_100n_16V_0402', 'C2', 86.36, inp[1]); s.junction(c2.pin(1)); s.power('GND', c2.pin(2))
    vp = u1.pin('V+')
    s.wire(vp, (vp[0], 45.72)); s.power('+3V3', (vp[0], 45.72))
    s.junction((vp[0], 48.26)); c3 = V(s, 'C_100n_16V_0402', 'C3', 119.38, 48.26)
    s.wire((vp[0], 48.26), c3.pin(1)); s.power('GND', c3.pin(2))
    s.power('GND', u1.pin('V-'))
    s.wire(out, (129.54, out[1])); s.label('OC_n', (129.54, out[1]))
    tp(s, 'TP1', 'OC_n', (124.46, out[1]), left=True)

    # ---------------- latch and gate enable ----------------
    s.box(139.7, 33.02, 284.48, 101.6, 'Fault latch and gate enable')
    u2 = ic(s, 'SN74LVC1G74', 'U2', (193.04, 66.04), refpos=(198.12, 80.01), valpos=(198.12, 82.55))
    D, CLR, CLK, Q, QN = u2.pin('D'), u2.pin('~{CLR}'), u2.pin('CLK'), u2.pin('Q'), u2.pin('~{Q}')
    VCC, PRE, G2 = u2.pin('VCC'), u2.pin('~{PRE}'), u2.pin('GND')
    s.label('OC_n', (147.32, CLR[1])); s.wire((147.32, CLR[1]), CLR)
    s.wire(D, (172.72, D[1])); s.power('+3V3', (172.72, D[1]))
    s.power('+3V3', PRE)
    s.wire(VCC, (VCC[0], 43.18)); s.power('+3V3', (VCC[0], 43.18))
    s.junction((VCC[0], 45.72)); c4 = V(s, 'C_100n_16V_0402', 'C4', 180.34, 45.72,
                                         refpos=(177.8, 46.99), valpos=(177.8, 49.53), justify='right')
    s.wire((VCC[0], 45.72), c4.pin(1)); s.power('GND', c4.pin(2))
    s.power('GND', G2)
    s.noconn(QN)
    GY = 88.9
    s.hlabel('GATE_EN_IN', (152.4, GY), 'input'); s.wire((152.4, GY), (215.9, GY))
    s.wire(CLK, (172.72, CLK[1]), (172.72, GY)); s.junction((172.72, GY))
    r4 = V(s, 'R_10k_0402', 'R4', 157.48, GY); s.junction(r4.pin(1)); s.power('GND', r4.pin(2))
    u3 = ic(s, 'SN74LVC1G08', 'U3', (228.6, 63.5), refpos=(236.22, 68.58), valpos=(236.22, 71.12))
    s.wire(Q, u3.pin('A')); s.wire((215.9, GY), (215.9, u3.pin('B')[1]), u3.pin('B'))
    v3 = u3.pin('VCC')
    s.wire(v3, (v3[0], 45.72)); s.power('+3V3', (v3[0], 45.72))
    s.junction((v3[0], 48.26)); c5 = V(s, 'C_100n_16V_0402', 'C5', 238.76, 48.26)
    s.wire((v3[0], 48.26), c5.pin(1)); s.power('GND', c5.pin(2))
    s.power('GND', u3.pin('GND'))
    y = u3.pin('Y')
    s.wire(y, (264.16, y[1])); s.hlabel('GATE_EN', (264.16, y[1]), 'output', rot=0)
    tp(s, 'TP2', 'GATE_EN', (254.0, y[1]))
    # fault output taken from Q
    JX = 212.09
    s.junction((JX, Q[1]))
    r5 = H(s, 'R_33R_0402', 'R5', 243.84, 38.1)
    s.wire((JX, Q[1]), (JX, 38.1), r5.pin(1)); s.wire(r5.pin(2), (264.16, 38.1))
    s.hlabel('FAULT_n', (264.16, 38.1), 'output', rot=0)

    # ---------------- temperature ----------------
    s.box(12.7, 106.68, 137.16, 165.1, 'Board temperature')
    u4 = ic(s, 'LM75B', 'U4', (88.9, 134.62), refpos=(99.06, 139.7), valpos=(99.06, 142.24), value='LM75BD')
    sda, scl = u4.pin('SDA'), u4.pin('SCL')
    s.hlabel('SDA', (45.72, sda[1]), 'bidirectional'); s.wire((45.72, sda[1]), sda)
    r7 = V(s, 'R_4k7_0402', 'R7', 63.5, sda[1] - 7.62); s.power('+3V3', r7.pin(1)); s.junction(r7.pin(2))
    s.hlabel('SCL', (25.4, scl[1]), 'bidirectional'); s.wire((25.4, scl[1]), scl)
    r6 = V(s, 'R_4k7_0402', 'R6', 33.02, scl[1] - 7.62, refpos=(30.48, scl[1] - 5.08), valpos=(30.48, scl[1] - 2.54), justify='right')
    s.power('+3V3', r6.pin(1)); s.junction(r6.pin(2))
    a0, a1, a2 = u4.pin('A0'), u4.pin('A1'), u4.pin('A2')
    for p in (a0, a1, a2):
        s.wire(p, (71.12, p[1]))
    s.wire((71.12, a0[1]), (71.12, a2[1] + 5.08)); s.junction((71.12, a1[1])); s.junction((71.12, a2[1]))
    s.power('GND', (71.12, a2[1] + 5.08))
    v4 = u4.pin('VCC')
    s.wire(v4, (v4[0], 114.3)); s.power('+3V3', (v4[0], 114.3))
    s.junction((v4[0], 116.84)); c6 = V(s, 'C_100n_16V_0402', 'C6', 106.68, 116.84)
    s.wire((v4[0], 116.84), c6.pin(1)); s.power('GND', c6.pin(2))
    s.power('GND', u4.pin('GND'))
    s.noconn(u4.pin('OS'))

    notes(s, 142.24, 111.76, [
        'U701 trips when I_BUS (50 mV/A) passes 1.32 V (R702/R703): about 26 A on the DC link.',
        '   R701/C701 filter out switching spikes (100 ns).',
        'U702 latches the trip: OC_n low clears Q, which takes GATE_EN and FAULT_n low.',
        '   Every FET turns off within about 100 ns, with no help from the FPGA.',
        'To re-arm, the FPGA takes GATE_EN_IN low and then high. The rising edge clocks Q',
        '   back to 1 (D is tied high). A trip that is still present holds CLR low.',
        'R704 keeps GATE_EN_IN low when the ribbon is unplugged, so the gates stay off.',
        'U701 has no hysteresis because the latch makes it unnecessary.',
        'U704 (I2C address 0x48) sits next to the GaN stages. OS is unused: the FPGA polls it.',
        '   R706/R707 are the I2C pull-ups for the ribbon.',
        'All passives on this sheet are 0402. Refs on this sheet are 7xx.',
    ])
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
            ('SD_IV', 'input'), ('SD_VBUS', 'input'), ('SCL', 'bidirectional'), ('SDA', 'bidirectional')]
    for i, (n, shape) in enumerate(sigs):
        p = odd(6 + i)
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

    s.box(12.7, 137.16, 101.6, 165.1, 'Mounting holes (M3)')
    for i in range(4):
        x = 25.4 + 20.32 * i
        s.place('Mechanical:MountingHole', 'H%d' % (i + 1), 'M3', (x, 152.4), fp='MountingHole:MountingHole_3.2mm_M3',
                in_bom=False, refpos=(x - 2.54, 147.32), valpos=(x - 2.54, 157.48), justify='left')

    notes(s, 195.58, 45.72, [
        'Odd pins: 1-11 PWM UH, UL, VH, VL,',
        '   WH, WL; 13 GATE_EN_IN; 15 FAULT_n;',
        '   17 SD_CLK; 19 SD_IU; 21 SD_IV;',
        '   23 SD_VBUS; 25 SCL; 27 SDA;',
        '   29/31 spare; 33-39 +5V.',
        'Every even pin is GND, so each signal',
        '   has its own return wire.',
        '+5V flows from this board (U501) to',
        '   the control board.',
        'The six PWM lines leave as one bus',
        '   and fan out on the root sheet.',
        'J801 had low LCSC stock (120) on',
        '   13 Dec 2026. Any shrouded 2x20',
        '   2.54 mm header fits.',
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
        'Rev A power board: 3 x LMG2100R044, AMC1306 current sensing, 48 V rated, 24 V / 10 A tests.',
        'Sheets: board-to-board, half-bridge x3, current sensing, protections, DC bus, aux supplies.'))
    subs = {}   # file -> list of (path, ref fn)
    def add(file, name, at, size, pins, page, k):
        su, locs = r.sheet(file, name, at, size, pins, str(page))
        subs.setdefault(file, []).append(('/%s/%s' % (r.uuid, su), renum(k)))
        return locs

    # board-to-board, left column
    b2b = add('board-to-board.kicad_sch', 'Board-to-board connector', (20.32, 30.48), (38.1, 132.08),
              [(PWM_BUS, 'output', 'right', 2.54),
               ('SD_CLK', 'output', 'right', 60.96), ('SD_IU', 'input', 'right', 66.04),
               ('SD_IV', 'input', 'right', 71.12), ('SD_VBUS', 'input', 'right', 76.2),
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
    cs = add('current-sense.kicad_sch', 'Current sensing and motor output', (180.34, 30.48), (45.72, 101.6),
             [('PHASE_U', 'passive', 'left', 10.16), ('PHASE_V', 'passive', 'left', 43.18),
              ('PHASE_W', 'passive', 'left', 76.2), ('SD_CLK', 'input', 'right', 20.32),
              ('SD_IU', 'output', 'right', 30.48), ('SD_IV', 'output', 'right', 40.64),
              ('SD_VBUS', 'output', 'right', 50.8)], 6, 6)
    for n in ('SD_CLK', 'SD_IU', 'SD_IV', 'SD_VBUS'):
        x, y = cs[n]; r.wire((x, y), (x + 12.7, y)); r.label(n, (x + 12.7, y))
        x, y = b2b[n]; r.wire((x, y), (x + 12.7, y)); r.label(n, (x + 12.7, y))

    # protections, below the half-bridges, wired straight to the connector sheet
    pr = add('protections.kicad_sch', 'Protections', (109.22, 137.16), (40.64, 27.94),
             [('GATE_EN_IN', 'input', 'left', 5.08), ('FAULT_n', 'output', 'left', 10.16),
              ('SCL', 'bidirectional', 'left', 15.24), ('SDA', 'bidirectional', 'left', 20.32),
              ('GATE_EN', 'output', 'right', 5.08), ('I_BUS', 'input', 'right', 15.24)], 7, 7)
    for n in ('GATE_EN_IN', 'FAULT_n', 'SCL', 'SDA'):
        r.wire(b2b[n], pr[n])
    x, y = pr['GATE_EN']; r.wire((x, y), (162.56, y)); r.label('GATE_EN', (162.56, y))

    dc = add('dc-bus.kicad_sch', 'Power input and DC bus', (180.34, 147.32), (40.64, 12.7),
             [('I_BUS', 'output', 'left', 5.08)], 8, 4)
    r.wire(pr['I_BUS'], dc['I_BUS'])
    add('aux-supplies.kicad_sch', 'Aux supplies', (231.14, 147.32), (40.64, 12.7), [], 9, 5)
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
