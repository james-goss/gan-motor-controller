"""Phase U / V / W half-bridge sheets."""
from base import S, G


def bridge(ph):
    n = 'UVW'.index(ph) + 1
    r = lambda k: '%s%d%02d' % (k[0], n, int(k[1:]))   # 'C01' -> 'C101'
    shunt = ph != 'W'
    s = S('Phase %s half-bridge' % ph, 'bridge-%s.kicad_sch' % ph.lower())
    s.notes(['Gate inhibit: each gate input is PWM AND ENABLE, so a cleared ENABLE turns both GaN switches off.',
             'Generate complementary PWM with dead time in the FPGA. Keep bypass and bootstrap loops short.',
             ('Shunt R%d10 has Kelvin taps (SW_%s, PH_%s) to the INA241 on the current sensing sheet.' % (n, ph, ph))
             if shunt else 'Phase W has no shunt. Its current is -(Iu + Iv).'])

    # ---------------- gate inhibit ----------------
    s.box(15.24, 33.02, 104.14, 104.14, 'Gate inhibit')
    X, Y = 66.04, 63.5
    s.part(r('U02'), (X, Y))
    u = r('U02')
    a1, b1, b2, a2 = s.P(u, '1'), s.P(u, '2'), s.P(u, '6'), s.P(u, '5')
    # PWM high input with pull-down
    yh = 45.72
    s.hl('%s_H' % ph, (25.4, yh), 'input')
    s.wire((25.4, yh), (55.88, yh), (55.88, a1[1]), a1)
    s.vpart(r('R01'), 40.64, yh); s.gnd((40.64, yh + 7.62))
    # PWM low input with pull-down
    yl = 83.82
    s.hl('%s_L' % ph, (25.4, yl), 'input')
    s.wire((25.4, yl), (55.88, yl), (55.88, a2[1]), a2)
    s.vpart(r('R02'), 40.64, yl); s.gnd((40.64, yl + 7.62))
    # shared ENABLE on both B inputs
    s.hl('ENABLE', (25.4, Y), 'input')
    s.wire(b1, (53.34, b1[1]), (53.34, b2[1]), b2)
    s.wire((25.4, Y), (53.34, Y))
    # supply + decoupling
    vcc, gnd = s.P(u, '8'), s.P(u, '4')
    s.wire(vcc, (X, 48.26), (93.98, 48.26))
    s.rail('V33', (X, 48.26))
    s.decap(r('C08'), 93.98, 48.26)
    s.gnd(gnd)
    # outputs to the bridge
    y1, y2 = s.P(u, '7'), s.P(u, '3')
    s.wire(y1, (76.2, y1[1])); s.lbl('%s_HI' % ph, (76.2, y1[1]))
    s.wire(y2, (76.2, y2[1])); s.lbl('%s_LO' % ph, (76.2, y2[1]))

    # ---------------- half-bridge ----------------
    s.box(109.22, 33.02, 276.86, 124.46, 'GaN half-bridge (LMG2100)')
    X, Y = 160.02, 76.2
    q = r('U01')
    s.part(q, (X, Y), refpos=(X - 10.16, Y - 13.97), valpos=(X - 10.16, Y - 11.43), justify='left')
    hi, li, vc, ag = s.P(q, '12'), s.P(q, '13'), s.P(q, '14'), s.P(q, '15')
    vin, hb, hs, sw = s.P(q, '7'), s.P(q, '10'), s.P(q, '11'), s.P(q, '5')
    s.wire((134.62, hi[1]), hi); s.lbl('%s_HI' % ph, (134.62, hi[1]))
    s.wire((134.62, li[1]), li); s.lbl('%s_LO' % ph, (134.62, li[1]))
    # gate-drive supply with its two caps
    s.wire(vc, (119.38, vc[1]))
    s.rail('GATE5', (119.38, vc[1]))
    s.decap(r('C01'), 139.7, vc[1])
    s.decap(r('C02'), 129.54, vc[1])
    s.wire(ag, (147.32, ag[1]), (147.32, ag[1] + 5.08)); s.gnd((147.32, ag[1] + 5.08))
    # power ground pins tied together
    pg = sorted([s.P(q, k) for k in ('6', '17', '18') if k in [pp['num'] for pp in s.parts[(q, 1)].ls.pins]])
    yb = pg[0][1] + 2.54
    for p in pg:
        s.wire(p, (p[0], yb))
    s.wire((pg[0][0], yb), (pg[-1][0], yb))
    s.wire((X, yb), (X, yb + 2.54)) if (X, pg[0][1]) not in pg else None
    s.gnd((X, yb + 2.54) if (X, pg[0][1]) not in pg else (X, yb))
    # DC bus input and its local capacitors
    yr = 48.26
    s.wire(vin, (172.72, vin[1]), (172.72, yr), (243.84, yr))
    s.rail('BUS', (172.72, yr))
    for i, c in enumerate(('C04', 'C05', 'C06', 'C09', 'C10')):
        s.decap(r(c), 182.88 + i * 15.24, yr)
    # bootstrap
    xb = 180.34
    s.wire(hb, (xb, hb[1]))
    s.vpart(r('C03'), xb, hb[1])
    s.wire(hs, (172.72, hs[1]), (172.72, sw[1]))
    # switch node -> shunt -> phase pad
    ys = sw[1]
    if shunt:
        s.wire(sw, (198.12, ys))
        s.hpart(r('R10'), 198.12, ys, refpos=(201.93, ys - 3.81), valpos=(201.93, ys + 3.81))
        s.wire((205.74, ys), (246.38, ys))
    else:
        s.wire(sw, (246.38, ys))
    s.part(r('J01'), (254.0, ys), refpos=(251.46, ys - 3.81), valpos=(251.46, ys + 3.81), justify='left')
    if shunt:
        # Kelvin taps out to the current-sense sheet
        s.wire((193.04, ys), (193.04, 109.22), (266.7, 109.22))
        s.hl('SW_%s' % ph, (266.7, 109.22), 'output', side='right')
        s.wire((210.82, ys), (210.82, 104.14), (266.7, 104.14))
        s.hl('PH_%s' % ph, (266.7, 104.14), 'output', side='right')
        s.text('Kelvin taps across R%d10 to the INA241 (current sensing sheet)' % n, (210.82, 116.84))
    s.finish()
    return s
