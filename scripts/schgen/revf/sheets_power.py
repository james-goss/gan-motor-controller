"""Power input / DC link / gate supply sheet and the logic rails sheet."""
from base import S, G, buck, ldo


def power_input():
    s = S('Power input, DC link and 5 V supplies', 'power-input.kicad_sch')
    s.notes(['J1 XT30 takes the 6S pack (28 V max). D1 clamps transients on VIN before the DC-link shunt R1.',
             'U5 reads the DC-link current across R1 (Kelvin taps). I_BUS feeds the trip comparator and the ADS1115.',
             'C3 and C4 are optional bulk positions (DNP).',
             'GATE5 powers the GaN drivers. SYS5 is GATE5 or USB 5 V through ideal diodes U41 and U50.'])

    # ---------------- input and DC link ----------------
    s.box(15.24, 27.94, 195.58, 104.14, 'Power input and DC link')
    s.part('J1', (30.48, 60.96), refpos=(25.4, 52.07), valpos=(25.4, 54.61), justify='left')
    pos, neg = s.P('J1', '1'), s.P('J1', '2')
    y = pos[1]
    s.wire(pos, (88.9, y))
    s.flag((73.66, y))
    s.part('D1', (60.96, y + 3.81), rot=270, refpos=(64.77, y + 2.54), valpos=(64.77, y + 5.08), justify='left')
    s.gnd((60.96, y + 7.62))
    s.wire(neg, (45.72, neg[1]), (45.72, neg[1] + 10.16))
    s.gnd((45.72, neg[1] + 10.16))
    s.wire((45.72, neg[1] + 5.08), (40.64, neg[1] + 5.08))
    s.flag((40.64, neg[1] + 5.08), rot=180)
    s.lbl('VIN', (48.26, y))
    s.hpart('R1', 88.9, y, refpos=(92.71, y - 3.81), valpos=(92.71, y - 6.35))
    s.wire((96.52, y), (190.5, y))
    s.rail('BUS', (109.22, y))
    s.flag((190.5, y))
    for c, x in (('C1', 124.46), ('C2', 139.7), ('C3', 154.94), ('C4', 177.8)):
        s.decap(c, x, y)
    # DC-link current amplifier
    X, Y = 101.6, 88.9
    s.part('U5', (X, Y), tpos='br')
    inm, inp = s.P('U5', '4'), s.P('U5', '3')
    s.wire((100.33, y), (100.33, 71.12), (88.9, 71.12), (88.9, inm[1]), inm)
    s.wire((85.09, y), (85.09, inp[1]), inp)
    vs = s.P('U5', '5')
    s.wire(vs, (X, 76.2), (115.57, 76.2))
    s.rail('V33', (X, 76.2))
    s.decap('C77', 115.57, 76.2)
    s.gnd(s.P('U5', '2'))
    out = s.P('U5', '1')
    s.wire(out, (134.62, out[1]))
    s.hl('I_BUS', (134.62, out[1]), 'output', side='right')
    s.text('Kelvin taps across R1', (55.88, 80.01))

    # ---------------- gate supply buck ----------------
    s.box(15.24, 109.22, 195.58, 162.56, 'Gate-drive supply GATE5 (LMR16006, 5 V)')
    buck(s, 'U40', 76.2, 134.62, 'BUS', ['C40'], 'C50', 'L40', 'R50', 'R51', ['C41'], 'GATE5',
         diode='D5', en=None, flag=True)

    # ---------------- SYS5 power-path ----------------
    s.box(203.2, 27.94, 284.48, 104.14, 'SYS5: GATE5 or USB (ideal-diode OR)')
    o1 = ldo(s, 'U41', 238.76, 50.8, 'GATE5', 'C51', None, None)
    o2 = ldo(s, 'U50', 238.76, 81.28, 'USB5', 'C52', None, None)
    xj = 256.54
    s.wire(o1, (xj, o1[1]), (xj, o2[1]), o2)
    s.wire((xj, o1[1]), (276.86, o1[1]))
    s.decap('C53', 266.7, o1[1])
    s.rail('SYS5', (276.86, o1[1]))
    s.wire((xj, o2[1]), (xj, o2[1] + 5.08)); s.flag((xj, o2[1] + 5.08), rot=180)

    # ---------------- mounting holes ----------------
    s.box(203.2, 109.22, 284.48, 139.7, 'Mounting holes (isolated)')
    for i, h in enumerate(('H1', 'H2', 'H3')):
        x = 218.44 + i * 22.86
        s.part(h, (x, 124.46), refpos=(x + 2.54, 123.19), valpos=(x + 2.54, 125.73), justify='left')
        s.nc(s.P(h, '1'))
    s.finish()
    return s


def logic_rails():
    s = S('Logic rails: 3V3, 1V0 core, 1V8 aux', 'logic-rails.kicad_sch')
    s.notes(['U42 makes V33 (3.3 V) and U43 makes CORE (1.0 V) from SYS5. U44 makes AUX18 (1.8 V) from V33.',
             'Divider values set each buck output. Keep the SW nodes small.'])
    s.box(15.24, 30.48, 165.1, 92.71, '3.3 V buck (TPS562242)')
    buck(s, 'U42', 63.5, 60.96, 'SYS5', ['C62'], 'C64', 'L42', 'R84', 'R85', ['C66', 'C68'], 'V33', flag=True)
    s.box(15.24, 99.06, 165.1, 161.29, '1.0 V core buck (TPS562242)')
    buck(s, 'U43', 63.5, 129.54, 'SYS5', ['C63'], 'C65', 'L43', 'R86', 'R87', ['C67', 'C69'], 'CORE', flag=True)
    s.box(172.72, 30.48, 279.4, 92.71, '1.8 V aux LDO (TPS7A2018)')
    out = ldo(s, 'U44', 220.98, 60.96, 'V33', 'C70', None, None)
    s.wire(out, (251.46, out[1]))
    s.decap('C71', 238.76, out[1])
    s.rail('AUX18', (251.46, out[1]))
    s.finish()
    return s
