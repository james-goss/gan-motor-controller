"""Phase current sensing, encoder, and trip / telemetry sheets."""
from base import S, G, bus_fan

ADC_BUS = 'ADC{CS CLK DI A B}'
ENC_BUS = 'ENC{CS CLK DI DO}'


def current_sense():
    s = S('Phase current sensing', 'current-sense.kicad_sch')
    s.notes(['INA241A3 amplifies each phase shunt (Kelvin taps from the bridge sheets). REF1 = REF3 gives a mid-scale offset.',
             'Phase W current is not measured: Iw = -(Iu + Iv). ADS7853 samples U and V at the same instant.',
             'R60 and R61 (0R) let each ADC reference be fed or isolated separately.'])

    def amp(n, ph, Y):
        r = lambda k: '%s%d%s' % (k[0], n, k[1:])
        u = r('U03')
        X = 50.8
        s.box(15.24, Y - 27.94, 101.6, Y + 25.4, 'Phase %s current amplifier' % ph)
        s.part(u, (X, Y), tpos='br')
        inp, inm, ref1, ref2 = s.P(u, '8'), s.P(u, '1'), s.P(u, '7'), s.P(u, '3')
        s.hl('SW_%s' % ph, (30.48, inp[1]), 'input'); s.wire((30.48, inp[1]), inp)
        s.hl('PH_%s' % ph, (30.48, inm[1]), 'input'); s.wire((30.48, inm[1]), inm)
        s.wire(ref1, (30.48, ref1[1])); s.lbl('REF3', (30.48, ref1[1]))
        s.wire(ref2, (ref2[0] - 2.54, ref2[1]), (ref2[0] - 2.54, ref2[1] + 2.54)); s.gnd((ref2[0] - 2.54, ref2[1] + 2.54))
        g, rs = s.P(u, '2'), s.P(u, '4')
        yb = g[1] + 2.54
        s.wire(g, (g[0], yb), (rs[0], yb), rs)
        s.gnd((X, yb))
        vs = s.P(u, '6')
        s.wire(vs, (X, vs[1] - 5.08), (X + 12.7, vs[1] - 5.08))
        s.rail('V33', (X, vs[1] - 5.08))
        s.decap(r('C11'), X + 12.7, vs[1] - 5.08)
        out = s.P(u, '5')
        xr = out[0] + 5.08
        s.wire(out, (xr, out[1]))
        s.hpart(r('R11'), xr, out[1], refpos=(xr + 3.81, out[1] + 3.81), valpos=(xr + 3.81, out[1] + 6.35))
        s.wire((xr + 7.62, out[1]), (xr + 17.78, out[1]))
        s.decap(r('C12'), xr + 12.7, out[1])
        s.lbl('ADC_%s' % ph, (xr + 17.78, out[1]))

    amp(1, 'U', 58.42)
    amp(2, 'V', 121.92)

    # ---------------- ADC ----------------
    s.box(116.84, 30.48, 284.48, 106.68, 'Dual simultaneous ADC (ADS7853)')
    X, Y = 190.5, 73.66
    s.part('U20', (X, Y), tpos='br')
    for pin, name in (('1', 'ADC_U'), ('8', 'ADC_V'), ('3', 'REFA'), ('6', 'REFB')):
        p = s.P('U20', pin)
        s.wire((p[0] - 12.7, p[1]), p); s.lbl(name, (p[0] - 12.7, p[1]))
    bp = sorted([s.P('U20', k) for k in ('2', '7', '15', '4', '5')])
    yb = bp[0][1] + 2.54
    for p in bp:
        s.wire(p, (p[0], yb))
    s.wire((bp[0][0], yb), (bp[-1][0], yb))
    s.gnd((X, yb))
    av, dv = s.P('U20', '16'), s.P('U20', '9')
    yt = av[1] - 12.7
    s.wire(av, (av[0], yt), (157.48, yt))
    s.decap('C74', 177.8, yt); s.decap('C76', 167.64, yt)
    s.rail('SYS5', (157.48, yt))
    s.wire(dv, (dv[0], yt), (205.74, yt))
    s.decap('C75', 200.66, yt)
    s.rail('V33', (205.74, yt))
    # chip select pull-up, then the SPI bus to the FPGA
    cs = s.P('U20', '11')
    s.part('R63', (215.9, cs[1] - 3.81), rot=180, refpos=(213.36, cs[1] - 5.08), valpos=(213.36, cs[1] - 2.54), justify='left')
    s.rail('V33', (215.9, cs[1] - 7.62))
    bus_fan(s, ADC_BUS, [('CS', cs), ('CLK', s.P('U20', '12')), ('DI', s.P('U20', '10')),
                         ('A', s.P('U20', '13')), ('B', s.P('U20', '14'))],
            236.22, side='right', hl=(256.54, 50.8), shape='bidirectional', stub=15.24)

    # ---------------- reference ----------------
    s.box(116.84, 111.76, 284.48, 160.02, 'Reference (REF3030, 3.0 V)')
    X, Y = 160.02, 129.54
    s.part('U21', (X, Y), tpos='tl')
    vin, out = s.P('U21', '1'), s.P('U21', '2')
    s.wire((132.08, Y), vin); s.rail('SYS5', (132.08, Y)); s.decap('C20', 139.7, Y)
    s.gnd(s.P('U21', '3'))
    xj = 190.5
    s.wire(out, (xj, Y))
    s.lbl('REF3', (172.72, Y))
    s.decap('C21', 182.88, Y)
    s.wire((xj, Y), (xj, Y + 17.78))
    for rr, cc, name, y in (('R60', 'C72', 'REFA', Y), ('R61', 'C73', 'REFB', Y + 17.78)):
        s.wire((xj, y), (195.58, y))
        s.hpart(rr, 195.58, y, refpos=(199.39, y - 3.81), valpos=(199.39, y - 6.35))
        s.wire((203.2, y), (226.06, y))
        s.decap(cc, 215.9, y)
        s.lbl(name, (226.06, y))
    s.finish()
    return s


def encoder():
    s = S('Rotor position encoder', 'encoder.kicad_sch')
    s.notes(['AS5047P reads the diametric magnet on the motor shaft over SPI (mode 1).',
             'U30, C30 and C31 sit on the back of the board, centred on the shaft.',
             'ABI and UVW outputs are not used.'])
    s.box(48.26, 33.02, 241.3, 142.24, 'Magnetic angle sensor (AS5047P)')
    X, Y = 127.0, 88.9
    s.part('U30', (X, Y), tpos='br')
    v1, v2 = s.P('U30', '11'), s.P('U30', '12')
    yt = v1[1] - 7.62
    s.wire(v1, (v1[0], yt)); s.wire(v2, (v2[0], yt))
    s.wire((v2[0], yt), (93.98, yt))
    s.decap('C30', 114.3, yt); s.decap('C31', 104.14, yt)
    s.rail('V33', (93.98, yt))
    t = s.P('U30', '5')
    s.wire(t, (t[0] - 5.08, t[1]), (t[0] - 5.08, t[1] + 5.08)); s.gnd((t[0] - 5.08, t[1] + 5.08))
    s.gnd(s.P('U30', '13'))
    for k in ('7', '6', '14', '10', '9', '8'):
        s.nc(s.P('U30', k))
    cs = s.P('U30', '1')
    s.part('R62', (152.4, cs[1] - 3.81), rot=180, refpos=(154.94, cs[1] - 5.08), valpos=(154.94, cs[1] - 2.54), justify='right')
    s.rail('V33', (152.4, cs[1] - 7.62))
    bus_fan(s, ENC_BUS, [('CS', cs), ('CLK', s.P('U30', '2')), ('DI', s.P('U30', '4')), ('DO', s.P('U30', '3'))],
            187.96, side='right', hl=(213.36, 63.5), shape='bidirectional', stub=27.94)
    s.finish()
    return s


def trip():
    s = S('Overcurrent trip, enable latch and telemetry', 'trip-telemetry.kicad_sch')
    s.notes(['ENABLE = ARMED AND RUN. The FPGA arms the latch with a rising edge on ARM, then drives RUN.',
             'An overcurrent pulls OC_OK low, which clears the latch: ENABLE drops and TRIPPED goes high until re-armed.',
             'Trip level: LIMIT = 3.3 V x 10k / (23k2 + 10k) compared with I_BUS from the DC-link amplifier.',
             'ADS1115 at I2C address 0x48 (ADDR to GND) reads bus voltage, bus current and board temperature.'])

    # ---------------- comparator ----------------
    s.box(15.24, 27.94, 121.92, 101.6, 'Overcurrent comparator (TLV3201)')
    X, Y = 76.2, 66.04
    s.part('U4', (X, Y), tpos='br')
    ip, im, out = s.P('U4', '3'), s.P('U4', '4'), s.P('U4', '1')
    xd = 45.72
    s.vpart('R64', xd, ip[1] - 7.62); s.rail('V33', (xd, ip[1] - 7.62))
    s.vpart('R65', xd, ip[1]); s.gnd((xd, ip[1] + 7.62))
    s.wire((xd, ip[1]), ip); s.lbl('LIMIT', (57.15, ip[1]))
    yi = ip[1] + 15.24
    s.hl('I_BUS', (22.86, yi), 'input')
    s.wire((22.86, yi), (58.42, yi), (58.42, im[1]), im)
    vc = s.P('U4', '5')
    s.wire(vc, (X, vc[1] - 5.08), (91.44, vc[1] - 5.08)); s.rail('V33', (X, vc[1] - 5.08))
    s.decap('C78', 91.44, vc[1] - 5.08)
    s.gnd(s.P('U4', '2'))
    s.wire(out, (104.14, out[1]))
    s.hl('OC_OK', (104.14, out[1]), 'output', side='right')

    # ---------------- latch and enable ----------------
    s.box(129.54, 27.94, 284.48, 101.6, 'Arm latch and gate enable')
    X, Y = 185.42, 63.5
    s.part('U6', (X, Y))
    d, clk, q, qn = s.P('U6', '2'), s.P('U6', '1'), s.P('U6', '5'), s.P('U6', '3')
    pre, vcc, clr = s.P('U6', '7'), s.P('U6', '8'), s.P('U6', '6')
    yt = pre[1] - 7.62
    s.wire(d, (d[0] - 5.08, d[1]), (d[0] - 5.08, yt))
    s.wire((149.86, yt), (vcc[0], yt))
    s.wire(pre, (pre[0], yt)); s.wire(vcc, (vcc[0], yt))
    s.rail('V33', (149.86, yt)); s.decap('C79', 157.48, yt)
    s.gnd(s.P('U6', '4'))
    s.hl('ARM', (147.32, clk[1]), 'input'); s.wire((147.32, clk[1]), clk)
    s.vpart('R66', 157.48, clk[1]); s.gnd((157.48, clk[1] + 7.62))
    s.wire(clr, (clr[0], 91.44), (147.32, 91.44)); s.hl('OC_OK', (147.32, 91.44), 'input')
    # AND gate
    X2 = 236.22
    s.part('U7', (X2, Y), tpos='br')
    a, b, y = s.P('U7', '1'), s.P('U7', '2'), s.P('U7', '4')
    s.wire(q, (a[0], q[1])) if q[1] == a[1] else s.wire(q, (215.9, q[1]), (215.9, a[1]), a)
    s.lbl('ARMED', (205.74, q[1]))
    v7 = s.P('U7', '5')
    s.wire(v7, (X2, yt), (248.92, yt)); s.rail('V33', (X2, yt)); s.decap('C80', 248.92, yt)
    s.gnd(s.P('U7', '3'))
    s.wire(qn, (208.28, qn[1]), (208.28, 96.52), (271.78, 96.52))
    s.hl('TRIPPED', (271.78, 96.52), 'output', side='right')
    s.wire(b, (223.52, b[1]), (223.52, 83.82), (271.78, 83.82))
    s.hl('RUN', (271.78, 83.82), 'input', side='right')
    s.vpart('R67', 261.62, 83.82); s.gnd((261.62, 91.44))
    s.wire(y, (271.78, y[1]))
    s.hl('ENABLE', (271.78, y[1]), 'output', side='right')
    s.vpart('R68', 264.16, y[1]); s.gnd((264.16, y[1] + 7.62))

    # ---------------- telemetry ADC ----------------
    s.box(15.24, 106.68, 205.74, 165.1, 'Telemetry ADC (ADS1115, I2C 0x48)')
    X, Y = 101.6, 144.78
    s.part('U49', (X, Y), tpos='br')
    a0, a1, a2, a3, ad = [s.P('U49', k) for k in ('4', '5', '6', '7', '1')]
    # bus voltage divider
    yv = 124.46
    s.vpart('R69', 40.64, yv - 7.62); s.rail('BUS', (40.64, yv - 7.62))
    s.vpart('R70', 40.64, yv); s.gnd((40.64, yv + 7.62))
    s.wire((40.64, yv), (86.36, yv), (86.36, a0[1]), a0)
    s.decap('C82', 53.34, yv)
    s.lbl('V_MON', (58.42, yv))
    # bus current
    s.hl('I_BUS', (78.74, a1[1]), 'input'); s.wire((78.74, a1[1]), a1)
    # NTC
    xn = 60.96
    s.vpart('R71', xn, a2[1] - 7.62); s.rail('V33', (xn, a2[1] - 7.62))
    s.vpart('RT1', xn, a2[1]); s.gnd((xn, a2[1] + 7.62))
    s.wire((xn, a2[1]), a2)
    s.decap('C83', 78.74, a2[1])
    s.lbl('NTC', (83.82, a2[1]))
    # unused input and address to ground
    s.wire(a3, (88.9, a3[1]), (88.9, ad[1] + 2.54)); s.wire(ad, (88.9, ad[1]))
    s.gnd((88.9, ad[1] + 2.54))
    vd = s.P('U49', '8')
    s.wire(vd, (X, vd[1] - 12.7), (116.84, vd[1] - 12.7)); s.rail('V33', (X, vd[1] - 12.7))
    s.decap('C81', 116.84, vd[1] - 12.7)
    s.gnd(s.P('U49', '3'))
    s.nc(s.P('U49', '2'))
    sda, scl = s.P('U49', '9'), s.P('U49', '10')
    s.wire(sda, (139.7, sda[1])); s.hl('SDA', (139.7, sda[1]), 'bidirectional', side='right')
    s.vpart('R72', 132.08, sda[1] - 7.62); s.rail('V33', (132.08, sda[1] - 7.62))
    s.wire(scl, (165.1, scl[1])); s.hl('SCL', (165.1, scl[1]), 'bidirectional', side='right')
    s.vpart('R73', 157.48, scl[1] - 7.62); s.rail('V33', (157.48, scl[1] - 7.62))
    s.finish()
    return s
