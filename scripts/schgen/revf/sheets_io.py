"""CAN, status LEDs, USB / JTAG / UART bridge sheets."""
from base import S, G, bus_fan

JTAG_BUS = 'JTAG{TCK TMS TDI TDO}'


def can_leds():
    s = S('CAN bus and status LEDs', 'can-leds.kicad_sch')
    s.notes(['TCAN1044 runs from SYS5 with 3.3 V logic (VIO). STBY high (R74) keeps it in standby until the FPGA pulls it low.',
             'JP1 is the optional 120R bus termination (not fitted by default).',
             'LEDs: BUS present, GATE5 present, V33 present, FPGA heartbeat, latched trip.'])

    # ---------------- CAN ----------------
    s.box(15.24, 27.94, 170.18, 91.44, 'CAN transceiver (TCAN1044)')
    X, Y = 91.44, 66.04
    s.part('U48', (X, Y), tpos='br')
    txd, rxd, stb = s.P('U48', '1'), s.P('U48', '4'), s.P('U48', '8')
    s.hl('CAN_TX', (30.48, txd[1]), 'input'); s.wire((30.48, txd[1]), txd)
    s.hl('CAN_RX', (30.48, rxd[1]), 'output'); s.wire((30.48, rxd[1]), rxd)
    ys = stb[1] + 12.7
    s.hl('STBY', (30.48, ys), 'input')
    s.wire((30.48, ys), (76.2, ys), (76.2, stb[1]), stb)
    s.part('R74', (55.88, ys - 3.81), rot=180, refpos=(58.42, ys - 5.08), valpos=(58.42, ys - 2.54), justify='right')
    s.rail('V33', (55.88, ys - 7.62))
    vcc, vio = s.P('U48', '3'), s.P('U48', '5')
    s.wire(vcc, (vcc[0], 43.18), (63.5, 43.18)); s.rail('SYS5', (63.5, 43.18))
    s.decap('C84', 73.66, 43.18)
    s.wire(vio, (vio[0], 35.56), (116.84, 35.56)); s.rail('V33', (116.84, 35.56))
    s.decap('C85', 106.68, 35.56)
    g1, g2 = s.P('U48', '2'), s.P('U48', '9')
    yb = g1[1] + 2.54
    s.wire(g1, (g1[0], yb), (g2[0], yb), g2); s.gnd((X, yb))
    canh, canl = s.P('U48', '7'), s.P('U48', '6')
    s.part('J4', (157.48, canh[1] + 2.54), refpos=(157.48, canh[1] - 6.35), valpos=(157.48, canh[1] - 3.81), justify='left')
    j1, j2, j3 = s.P('J4', '1'), s.P('J4', '2'), s.P('J4', '3')
    s.wire(canh, j1)
    s.lbl('CAN_H', (106.68, canh[1]))
    xj = 121.92
    s.vpart('JP1', xj, canh[1], refpos=(xj + 2.54, canh[1] - 5.08), valpos=(xj + 2.54, canh[1] - 2.54), justify='left')
    yl = canh[1] + 7.62
    s.wire(canl, (114.3, canl[1]), (114.3, yl), (137.16, yl), (137.16, j2[1]), j2)
    s.lbl('CAN_L', (127.0, yl))
    s.wire(j3, (144.78, j3[1]), (144.78, j3[1] + 7.62)); s.gnd((144.78, j3[1] + 7.62))

    # ---------------- LEDs ----------------
    s.box(15.24, 96.52, 170.18, 142.24, 'Status LEDs')
    srcs = [('R10', 'D10', 'BUS', None), ('R11', 'D11', 'GATE5', None), ('R12', 'D12', 'V33', None),
            ('R13', 'D13', None, 'HEART'), ('R14', 'D14', None, 'TRIPPED')]
    y0 = 114.3
    for i, (r, d, rail, hl) in enumerate(srcs):
        x = 30.48 + i * 27.94
        if rail:
            s.rail(rail, (x, y0))
        else:
            s.wire((x - 10.16, y0 - 5.08), (x, y0 - 5.08), (x, y0))
            s.hl(hl, (x - 10.16, y0 - 5.08), 'input')
        s.vpart(r, x, y0, refpos=(x + 2.54, y0 + 2.54), valpos=(x + 2.54, y0 + 5.08), justify='left')
        s.part(d, (x, y0 + 11.43), rot=90, refpos=(x + 3.81, y0 + 10.16), valpos=(x + 3.81, y0 + 12.7), justify='left')
        s.gnd((x, y0 + 15.24))
    s.finish()
    return s


def usb_jtag():
    s = S('USB debug: JTAG and UART bridge', 'usb-jtag.kicad_sch')
    s.notes(['CH347F (mode 1) bridges USB to JTAG for FPGA programming and to UART0 for the debug console.',
             'R75 to R77 are series resistors on the CH347 JTAG outputs. J7 (TC2030) is an alternative JTAG entry.',
             'USB5 from VBUS feeds the SYS5 ideal-diode OR on the power sheet.'])

    # ---------------- USB-C ----------------
    s.box(15.24, 27.94, 116.84, 119.38, 'USB-C connector and ESD')
    JX, JY = 30.48, 76.2
    s.part('J3', (JX, JY), refpos=(JX - 7.62, JY - 25.4), valpos=(JX - 7.62, JY - 22.86), justify='left')
    vb = s.P('J3', 'A4')
    dm1, dm2, dp1, dp2 = s.P('J3', 'A7'), s.P('J3', 'B7'), s.P('J3', 'A6'), s.P('J3', 'B6')
    cc1, cc2 = s.P('J3', 'A5'), s.P('J3', 'B5')
    UX = 91.44
    s.part('U47', (UX, dm1[1] + 2.54), tpos='br')
    um, up, umo, upo = s.P('U47', '3'), s.P('U47', '1'), s.P('U47', '4'), s.P('U47', '6')
    xv = dm1[0] + 5.08
    s.wire(dm1, um); s.wire(dp1, up)
    s.lbl('DM', (63.5, dm1[1])); s.lbl('DP', (63.5, dp1[1]))
    s.wire(dm2, (xv, dm2[1]), (xv, dm1[1]))
    s.wire(dp2, (xv, dp2[1]), (xv, dp1[1]))
    s.wire(umo, (104.14, umo[1])); s.lbl('DM', (104.14, umo[1]))
    s.wire(upo, (104.14, upo[1])); s.lbl('DP', (104.14, upo[1]))
    # VBUS
    uv = s.P('U47', '5')
    yv = vb[1] - 7.62
    s.wire(vb, (vb[0] + 2.54, vb[1]), (vb[0] + 2.54, yv), (106.68, yv))
    s.wire(uv, (uv[0], yv))
    s.rail('USB5', (106.68, yv))
    s.flag((99.06, yv))
    s.gnd(s.P('U47', '2'))
    # CC pull-downs
    s.wire(cc1, (cc1[0] + 5.08, cc1[1]))
    s.hpart('R78', cc1[0] + 5.08, cc1[1], refpos=(cc1[0] + 8.89, cc1[1] - 5.08), valpos=(cc1[0] + 8.89, cc1[1] - 2.54))
    s.rail('GND', (cc1[0] + 12.7, cc1[1]), rot=90)
    s.wire(cc2, (cc2[0] + 22.86, cc2[1]))
    s.hpart('R79', cc2[0] + 22.86, cc2[1], refpos=(cc2[0] + 26.67, cc2[1] - 5.08), valpos=(cc2[0] + 26.67, cc2[1] - 2.54))
    s.rail('GND', (cc2[0] + 30.48, cc2[1]), rot=90)
    for k in ('A8', 'B8'):
        s.nc(s.P('J3', k))
    sh = s.P('J3', 'SH')
    a1 = s.P('J3', 'A1')
    yg = max(sh[1], a1[1]) + 2.54
    s.wire(sh, (sh[0], yg), (a1[0], yg)); s.wire(a1, (a1[0], yg)); s.gnd((a1[0], yg))

    # ---------------- J7 ----------------
    s.box(15.24, 124.46, 116.84, 160.02, 'Tag-Connect JTAG (TC2030)')
    s.part('J7', (104.14, 144.78), refpos=(83.82, 154.94), valpos=(83.82, 157.48), justify='left')
    vt, tck, tms, tdi, tdo, gnd = [s.P('J7', k) for k in '142653']
    s.wire(vt, (88.9, vt[1])); s.rail('V33', (88.9, vt[1]))
    s.wire(gnd, (78.74, gnd[1]), (78.74, gnd[1] + 2.54)); s.gnd((78.74, gnd[1] + 2.54))
    bus_fan(s, JTAG_BUS, [('TCK', tck), ('TMS', tms), ('TDI', tdi), ('TDO', tdo)],
            50.8, side='left', hl=(55.88, vt[1] - 7.62), shape='bidirectional')

    # ---------------- CH347F ----------------
    s.box(124.46, 27.94, 284.48, 160.02, 'USB bridge (CH347F)')
    X, Y = 185.42, 99.06
    s.part('U46', (X, Y), tpos='br')
    rst, xi, xo = s.P('U46', '3'), s.P('U46', '1'), s.P('U46', '2')
    s.wire((129.54, rst[1]), rst)
    s.lbl('RESET', (152.4, rst[1]))
    s.part('R80', (139.7, rst[1] - 3.81), rot=180, refpos=(142.24, rst[1] - 5.08), valpos=(142.24, rst[1] - 2.54), justify='right')
    s.rail('V33', (139.7, rst[1] - 7.62))
    s.decap('C90', 129.54, rst[1])
    # crystal, vertical, pin 1 (XI) on top, ground pads left and right
    cx = 154.94
    cy = xi[1] + 11.43
    s.part('Y2', (cx, cy), rot=270, refpos=(cx - 12.7, cy + 6.35), valpos=(cx - 12.7, cy + 8.89), justify='left')
    y1, y3, y2g, y4g = s.P('Y2', '1'), s.P('Y2', '3'), s.P('Y2', '2'), s.P('Y2', '4')
    s.wire(y1, (cx, xi[1]), xi)
    s.wire((137.16, xi[1]), (cx, xi[1]))
    s.decap('C86', 137.16, xi[1])
    xr = xo[0] - 2.54
    yl = y3[1] + 7.62
    s.wire(y3, (cx, yl), (xr, yl), (xr, xo[1]), xo)
    s.decap('C87', 157.48 + 2.54, yl)
    for g in (y2g, y4g):   # case grounds point away from the crystal
        s.rail('GND', g, rot=270 if g[0] < cx else 90)
    # power
    vcc, vio = s.P('U46', '21'), s.P('U46', '6')
    yt = vcc[1] - 15.24
    s.wire(vcc, (vcc[0], yt)); s.wire(vio, (vio[0], yt))
    s.wire((min(vcc[0], vio[0]), yt), (215.9, yt))
    s.rail('V33', (215.9, yt))
    s.decap('C88', 195.58, yt); s.decap('C89', 205.74, yt)
    g1, g2 = s.P('U46', '20'), s.P('U46', '29')
    yb = g1[1] + 2.54
    s.wire(g1, (g1[0], yb), (g2[0], yb), g2); s.gnd((X, yb))
    # USB data from the connector box
    dm, dp = s.P('U46', '27'), s.P('U46', '28')
    s.wire((152.4, dm[1]), dm); s.lbl('DM', (152.4, dm[1]))
    s.wire((152.4, dp[1]), dp); s.lbl('DP', (152.4, dp[1]))
    # JTAG through series resistors
    xe = 233.68
    pts = []
    for i, (pin, r, m) in enumerate((('23', 'R75', 'TCK'), ('26', 'R77', 'TMS'), ('25', 'R76', 'TDI'))):
        p = s.P('U46', pin)
        xs = p[0] + 5.08 + i * 7.62
        s.wire(p, (xs, p[1]))
        s.hpart(r, xs, p[1], refpos=(xs + 3.81, p[1] - 2.54), valpos=(xs + 3.81, p[1] + 2.54))
        s.wire((xs + 7.62, p[1]), (xe, p[1]))
        pts.append((m, (xe, p[1])))
    p = s.P('U46', '24')
    s.wire(p, (xe, p[1]))
    pts.append(('TDO', (xe, p[1])))
    bus_fan(s, JTAG_BUS, pts, 254.0, side='right', hl=(259.08, 50.8), shape='bidirectional')
    # UART
    rx, tx = s.P('U46', '19'), s.P('U46', '22')
    s.wire(rx, (248.92, rx[1])); s.hl('UART_RX', (248.92, rx[1]), 'output', side='right')
    s.wire(tx, (248.92, tx[1])); s.hl('UART_TX', (248.92, tx[1]), 'input', side='right')
    for k in ('9', '17', '18', '10', '4', '5', '14', '16', '15', '13', '7', '11', '12', '8'):
        s.nc(s.P('U46', k))
    s.finish()
    return s
