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
FP_TP = 'TestPoint:TestPoint_Pad_D1.0mm'
PART = {
    'C_100n_16V_0402': dict(value='100n 16V', fp=FP_0402C, lcsc='C1525', mpn='CL05B104KO5NNNC'),
    'C_1u_25V_0402':   dict(value='1u 25V', fp=FP_0402C, lcsc='C52923', mpn='CL05A105KA5NQNC'),
    'C_100n_100V_0603': dict(value='100n 100V', fp=FP_0603C, lcsc='C5137616', mpn='FCC0603B104K101CT'),
    'C_1u_100V_0805':  dict(value='1u 100V', fp=FP_0805C, lcsc='C22392392', mpn='TCC0805X7R105K101FT'),
    'C_100p_100V_0603': dict(value='100p 100V C0G', fp=FP_0603C, lcsc='C107033', mpn='CC0603JRNPO0BN101'),
    'R_10k_0402':      dict(value='10k', fp=FP_0402R, lcsc='C25744', mpn='0402WGF1002TCE'),
    'R_10R_0603':      dict(value='10R 0.25W', fp=FP_0603R, lcsc='C510088', mpn='ESR03EZPF10R0'),
}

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
    s.box(12.7, 20.32, 96.52, 111.76, 'PWM gating')
    GX = 60.96
    kw = dict(fp='Package_SO:VSSOP-8_2.3x2mm_P0.5mm', lcsc='C91875', mpn='SN74LVC2G08DCUR')
    ua = s.place('74xGxx:74LVC2G08', 'U2', '74LVC2G08', (GX, 66.04), unit=1,
                 refpos=(GX, 59.69), valpos=(GX, 72.39), **kw)
    ub = s.place('74xGxx:74LVC2G08', 'U2', '74LVC2G08', (GX, 93.98), unit=2,
                 refpos=(GX, 87.63), valpos=(GX, 100.33), **kw)
    uc = s.place('74xGxx:74LVC2G08', 'U2', '74LVC2G08', (GX, 40.64), unit=3,
                 refpos=(GX - 6.35, 38.1), valpos=(GX - 6.35, 43.18), justify='right', **kw)
    # gate supply, with its decoupling cap beside the VCC pin
    vcc2, gnd2 = uc.pin('VCC'), uc.pin('GND')
    s.wire(vcc2, (GX, vcc2[1] - 5.08)); s.power('+3V3', (GX, vcc2[1] - 5.08))
    c8 = part(s, 'C_100n_16V_0402', 'C8', (GX + 15.24, vcc2[1] - 2.54 + 3.81))
    s.wire((GX, vcc2[1] - 2.54), c8.pin(1)); s.junction((GX, vcc2[1] - 2.54))
    s.power('GND', c8.pin(2)); s.power('GND', gnd2)
    # inputs from the board-to-board connector
    LX, RX, EX = 27.94, 33.02, 43.18
    a1, a2, b1, b2 = ua.pin('1'), ua.pin('2'), ub.pin('5'), ub.pin('6')
    s.hlabel('PWM_H', (LX, a1[1]), 'input'); s.wire((LX, a1[1]), a1)
    s.hlabel('PWM_L', (LX, b2[1]), 'input'); s.wire((LX, b2[1]), b2)
    r1 = part(s, 'R_10k_0402', 'R1', (RX, a1[1] + 3.81)); s.junction(r1.pin(1)); s.power('GND', r1.pin(2))
    r2 = part(s, 'R_10k_0402', 'R2', (RX, b2[1] + 3.81)); s.junction(r2.pin(1)); s.power('GND', r2.pin(2))
    s.wire(a2, (EX, a2[1]), (EX, b1[1]), b1)
    ey = 80.01
    s.hlabel('GATE_EN', (LX, ey), 'input'); s.wire((LX, ey), (EX, ey)); s.junction((EX, ey))
    # outputs leave the box as net labels, with test points
    for u, pin, name, tp in ((ua, '7', 'HI', 'TP1'), (ub, '3', 'LI', 'TP2')):
        o = u.pin(pin)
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
        'U2C is the supply pins (VCC, GND) of U2, the same 74LVC2G08 as U2A and U2B.',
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
# Root sheet
# ======================================================================================
def renum(k):
    """Sheet-local ref (C3, TP1, #PWR004) -> instance ref (C103 / C203 / C303)."""
    import re
    def f(ref):
        m = re.match(r'(#?[A-Z]+)(\d+)$', ref)
        return '%s%d%02d' % (m.group(1), k, int(m.group(2)))
    return f

def root(hb):
    r = Sheet('GaN power board (single axis)', comments=(
        'Rev A power board: 3 x LMG2100R044, AMC1306 current sensing, 48 V rated, 24 V / 10 A tests.',
        'Draft: only the half-bridge sheets exist so far.'))
    pins = [('PWM_H', 'input', 'left', 5.08), ('PWM_L', 'input', 'left', 10.16),
            ('GATE_EN', 'input', 'left', 15.24), ('PHASE', 'passive', 'right', 10.16)]
    inst = []
    for i, ph in enumerate('UVW'):
        x, y = 101.6, 45.72 + i * 35.56
        su, locs = r.sheet('half-bridge.kicad_sch', 'Phase %s half-bridge' % ph, (x, y), (40.64, 20.32), pins, str(2 + i))
        inst.append(('/%s/%s' % (r.uuid, su), renum(i + 1)))
        for n in ('PWM_H', 'PWM_L', 'GATE_EN'):
            px, py = locs[n]
            name = 'GATE_EN' if n == 'GATE_EN' else 'PWM_%s%s' % (ph, n[-1])
            r.wire((px - 12.7, py), (px, py)); r.label(name, (px - 12.7, py))
        px, py = locs['PHASE']
        r.wire((px, py), (px + 12.7, py)); r.label('PHASE_%s' % ph, (px + 12.7, py))
    # temporary: these rails get real sources on the power and aux-supply sheets
    for i, rail in enumerate(('VBUS', '+5V', '+3V3', 'GND')):
        x = 177.8 + i * 15.24
        if rail == 'GND':
            r.power('GND', (x, 38.1)); r.wire((x, 38.1), (x, 33.02)); r.flag((x, 33.02))
        else:
            r.power(rail, (x, 38.1)); r.wire((x, 38.1), (x, 40.64)); r.flag((x, 40.64), rot=180)
    r.text('Temporary PWR_FLAGs until the supply sheets exist', (177.8, 25.4))
    r.text('Still to draw: power input and DC bus, current sensing, protections, aux supplies, board-to-board connector.', (101.6, 160.02), 1.524)
    return r, inst

hb = half_bridge()
rt, inst = root(hb)
rt.write(os.path.join(OUT, 'power-board.kicad_sch'), [('/' + rt.uuid, lambda r: r)])
hb.write(os.path.join(OUT, 'half-bridge.kicad_sch'), inst)

# project file + library table
pro = os.path.join(OUT, 'power-board.kicad_pro')
if not os.path.exists(pro):
    json.dump({"meta": {"filename": "power-board.kicad_pro", "version": 3},
               "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
               "sheets": [[rt.uuid, "Root"]], "text_variables": {}}, open(pro, 'w'), indent=2)
open(os.path.join(OUT, 'sym-lib-table'), 'w').write(
    '(sym_lib_table\n  (version 7)\n  (lib (name "gan_power")(type "KiCad")(uri "${KIPRJMOD}/lib/gan_power.kicad_sym")(options "")(descr "Project symbols"))\n)\n')
print('written', OUT)
