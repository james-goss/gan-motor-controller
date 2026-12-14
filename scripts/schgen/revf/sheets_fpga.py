"""FPGA (XC7S25) sheets: configuration, user I/O banks and core power."""
from base import S, G, bus_fan

JTAG_BUS = 'JTAG{TCK TMS TDI TDO}'
ADC_BUS = 'ADC{CS CLK DI A B}'
ENC_BUS = 'ENC{CS CLK DI DO}'
PWM_BUS = 'PWM{U_H U_L V_H V_L W_H W_L}'


def _vcco(s, unit, X, caps, rail_dy=17.78, cap_dx=7.62, left=False):
    """Tie the VCCO pins on top of a bank unit to V33, decoupling caps to the right (or left)."""
    pins = sorted([s.P('U10', p, unit) for p in s.parts[('U10', unit)].vcco], key=lambda p: p[0])
    yt = pins[0][1] - rail_dy
    for p in pins:
        s.wire(p, (p[0], yt))
    sg = -1 if left else 1
    xe = X + sg * (cap_dx + (len(caps) - 1) * 10.16 + 7.62)
    s.wire((pins[-1 if left else 0][0], yt), (xe, yt))
    s.rail('V33', (xe, yt))
    for i, c in enumerate(caps):
        s.decap(c, X + sg * (cap_dx + i * 10.16), yt)


def _unit(s, unit, at, **kw):
    lib = 'RevF:XC7S25-1CSGA225I'
    x1, y1, x2, y2 = s.body_box(lib, unit)
    X, Y = at
    kw.setdefault('refpos', (round(X + x1, 4), round(Y - y1 + 3.81, 4)))
    kw.setdefault('valpos', (round(X + x1, 4), round(Y - y1 + 6.35, 4)))
    kw.setdefault('justify', 'left')
    kw.pop('tpos', None)
    p = s.part('U10', at, unit=unit, **kw)
    p.vcco = [pp['num'] for pp in p.ls.pins if pp['unit'] == unit and pp['name'].startswith('VCCO')]
    return p


def _nc_rest(s, unit, used):
    for pp in s.parts[('U10', unit)].ls.pins:
        if pp['unit'] == unit and pp['name'].startswith('IO') and pp['num'] not in used:
            s.nc(s.P('U10', pp['num'], unit))


def config():
    s = S('FPGA configuration: bank 0, SPI flash, bank 14', 'fpga-config.kicad_sch')
    s.notes(['Mode M[2:0] = 001: master SPI. The FPGA loads its bitstream from U45 at power-up; JTAG can also program it.',
             'CFGBVS = VCCO_0 = 3.3 V. PUDC_B high (R94): I/O pull-ups are off during configuration.',
             'XADC is unused: VCCADC on AUX18 with C1013, the analogue inputs and references tied to GND.'])
    s.box(15.24, 33.02, 284.48, 162.56, 'Configuration (bank 0), SPI flash and bank 14')
    # bank 14 first: its flash pins set the rows for everything else
    XB, YB = 236.22, 106.68
    _unit(s, 2, (XB, YB), tpos='br')
    pudc, fcs, fdi, fdo = [s.P('U10', k, 2) for k in ('K11', 'L11', 'H14', 'H15')]
    # flash
    XF, YF = 157.48, fdi[1]
    s.part('U45', (XF, YF), tpos='br')
    clk, cs, di, do = [s.P('U45', k) for k in '6152']
    assert (cs[1], di[1], do[1]) == (fcs[1], fdi[1], fdo[1]), (cs, fcs)
    s.wire(cs, fcs); s.wire(di, fdi); s.wire(do, fdo)
    s.lbl('FLASH_CS', (172.72, cs[1])); s.lbl('FLASH_DI', (172.72, di[1])); s.lbl('FLASH_DO', (172.72, do[1]))
    # pull-ups lifted clear of the flash labels; text kept outside the pair
    s.vpart('R93', 182.88, cs[1] - 15.24, refpos=(180.34, cs[1] - 12.7), valpos=(180.34, cs[1] - 10.16), justify='right')
    s.rail('V33', (182.88, cs[1] - 15.24)); s.wire((182.88, cs[1] - 7.62), (182.88, cs[1]))
    s.wire((190.5, pudc[1]), pudc)
    s.vpart('R94', 190.5, pudc[1] - 12.7, refpos=(193.04, pudc[1] - 10.16), valpos=(193.04, pudc[1] - 7.62))
    s.rail('V33', (190.5, pudc[1] - 12.7)); s.wire((190.5, pudc[1] - 5.08), (190.5, pudc[1]))
    tp = sorted([s.P('U45', k) for k in '837'], key=lambda p: p[0])
    yt = tp[0][1] - 7.62
    for p in tp:
        s.wire(p, (p[0], yt))
    s.wire((139.7, yt), (tp[-1][0], yt))
    s.rail('V33', (139.7, yt)); s.decap('C91', 144.78, yt)
    g1, g2 = s.P('U45', '4'), s.P('U45', '9')
    yb = g1[1] + 2.54
    s.wire(g1, (g1[0], yb), (g2[0], yb), g2); s.gnd((XF, yb))
    _vcco(s, 2, XB, ['C1016', 'C1017'])
    _nc_rest(s, 2, ('K11', 'L11', 'H14', 'H15'))

    # bank 0 / configuration unit
    XA = 101.6
    YA = round(clk[1] + 20.32, 4)
    _unit(s, 1, (XA, YA), tpos='br')
    P = lambda n: s.P('U10', n, 1)
    nm = {pp['name']: pp['num'] for pp in s.parts[('U10', 1)].ls.pins if pp['unit'] == 1}
    cclk = P(nm['CCLK_0'])
    assert cclk[1] == clk[1], (cclk, clk)
    s.wire(cclk, clk); s.lbl('CCLK', (129.54, clk[1]))
    # pull-ups
    for name, r, x, net in (('PROGRAM_B_0', 'R90', 53.34, 'PROGRAM'), ('INIT_B_0', 'R91', 45.72, 'INIT'),
                            ('DONE_0', 'R92', 38.1, 'DONE')):
        p = P(nm[name])
        s.wire((x, p[1]), p)
        s.vpart(r, x, p[1] - 7.62); s.rail('V33', (x, p[1] - 7.62))
        s.lbl(net, (63.5, p[1]))
    m0, cfg, m1, m2 = P(nm['M0_0']), P(nm['CFGBVS_0']), P(nm['M1_0']), P(nm['M2_0'])
    xt = m0[0] - 5.08
    s.wire(m0, (xt, m0[1]), (xt, cfg[1])); s.wire(cfg, (60.96, cfg[1])); s.rail('V33', (60.96, cfg[1]))
    s.wire(m1, (xt, m1[1]), (xt, m2[1])); s.wire(m2, (xt, m2[1])); s.gnd((xt, m2[1]))
    bus_fan(s, JTAG_BUS, [(k, P(nm[k + '_0'])) for k in ('TCK', 'TMS', 'TDI', 'TDO')],
            50.8, side='left', hl=(43.18, P(nm['TDO_0'])[1] + 7.62), shape='bidirectional')
    # XADC and spare analogue pins
    ga = [P(nm[k]) for k in ('GNDADC_0', 'VREFP_0', 'VREFN_0', 'VP_0', 'VN_0')]
    xg = ga[0][0] + 2.54
    for p in ga:
        s.wire(p, (xg, p[1]))
    s.wire((xg, ga[0][1]), (xg, ga[-1][1])); s.gnd((xg, ga[-1][1]))
    for k in ('DXP_0', 'DXN_0'):
        s.nc(P(nm[k]))
    vb = P(nm['VCCBATT_0'])
    s.wire(vb, (xg, vb[1])); s.gnd((xg, vb[1]))
    va = P(nm['VCCADC_0'])
    s.wire(va, (va[0] + 15.24, va[1])); s.rail('AUX18', (va[0] + 15.24, va[1]))
    s.decap('C1013', va[0] + 7.62, va[1])
    _vcco(s, 1, XA, ['C1014', 'C1015'], rail_dy=10.16, cap_dx=17.78, left=True)
    s.finish()
    return s


def io():
    s = S('FPGA user I/O: banks 15 and 34', 'fpga-io.kicad_sch', paper='A3')
    s.notes(['Bank 15: phase-current ADC and encoder SPI, debug UART, comparator flag OC_OK and the 100 MHz clock (B13, MRCC).',
             'Bank 34: six gate-drive PWM lines, latch ARM/RUN/TRIPPED, telemetry I2C, CAN and the heartbeat LED.',
             'All banks run at VCCO = 3.3 V (LVCMOS33). Unused I/O are left open.'])
    # ---------------- bank 15 ----------------
    s.box(15.24, 50.8, 228.6, 165.1, 'Bank 15: ADC, encoder, UART, clock')
    X3, Y3 = 175.26, 116.84
    _unit(s, 3, (X3, Y3), tpos='br')
    P3 = lambda n: s.P('U10', n, 3)
    clk = P3('B13')
    s.part('Y1', (71.12, clk[1]), refpos=(80.01, clk[1] - 10.16), valpos=(80.01, clk[1] - 7.62), justify='left')
    oe, gnd, out, vdd = [s.P('Y1', k) for k in '1234']
    if out[1] != clk[1]:
        s.wire(out, (out[0] + 2.54, out[1]), (out[0] + 2.54, clk[1]))
        s.wire((out[0] + 2.54, clk[1]), clk)
    else:
        s.wire(out, clk)
    s.lbl('CLK100', (124.46, clk[1]))
    s.gnd(gnd)
    yv = vdd[1] - 7.62
    s.wire(vdd, (vdd[0], yv))
    s.wire(oe, (oe[0] - 5.08, oe[1]), (oe[0] - 5.08, yv))
    s.wire((oe[0] - 17.78, yv), (vdd[0], yv)); s.rail('V33', (oe[0] - 17.78, yv))
    s.decap('C92', oe[0] - 12.7, yv)
    for k, name, shape in (('A5', 'UART_TX', 'output'), ('A6', 'UART_RX', 'input'), ('A8', 'OC_OK', 'input')):
        p = P3(k)
        s.wire((101.6, p[1]), p); s.hl(name, (101.6, p[1]), shape)
    bus_fan(s, ADC_BUS, [('CS', P3('D11')), ('CLK', P3('C6')), ('DI', P3('C7')), ('A', P3('D7')), ('B', P3('D8'))],
            111.76, side='left', hl=(96.52, P3('C8')[1] + 7.62), shape='bidirectional')
    bus_fan(s, ENC_BUS, [('CS', P3('B6')), ('CLK', P3('A7')), ('DI', P3('C9')), ('DO', P3('C8'))],
            119.38, side='left', hl=(96.52, P3('C8')[1] + 12.7), shape='bidirectional')
    _vcco(s, 3, X3, ['C1018', 'C1019'])
    _nc_rest(s, 3, ('B13', 'A5', 'A6', 'A8', 'D11', 'C6', 'C7', 'D7', 'D8', 'B6', 'A7', 'C9', 'C8'))

    # ---------------- bank 34 ----------------
    s.box(236.22, 50.8, 403.86, 165.1, 'Bank 34: gate drive, latch, I2C, CAN, LED')
    X4, Y4 = 355.6, 116.84
    _unit(s, 4, (X4, Y4), tpos='br')
    P4 = lambda n: s.P('U10', n, 4)
    pwm = [('U_H', 'M1'), ('U_L', 'L1'), ('V_H', 'M4'), ('V_L', 'M3'), ('W_H', 'N2'), ('W_L', 'M2')]
    bus_fan(s, PWM_BUS, [(m, P4(k)) for m, k in pwm], 297.18, side='left',
            hl=(276.86, P4("M1")[1] - 7.62), shape='output')
    for k, name, shape in (('P3', 'ARM', 'output'), ('N3', 'RUN', 'output'), ('P1', 'TRIPPED', 'input'),
                           ('N4', 'SDA', 'bidirectional'), ('P2', 'SCL', 'bidirectional'),
                           ('R4', 'CAN_TX', 'output'), ('R3', 'CAN_RX', 'input'), ('R2', 'STBY', 'output'),
                           ('N1', 'HEART', 'output')):
        p = P4(k)
        s.wire((309.88, p[1]), p); s.hl(name, (309.88, p[1]), shape)
    _vcco(s, 4, X4, ['C1020', 'C1022'])
    _nc_rest(s, 4, [k for _, k in pwm] + ['P3', 'N3', 'P1', 'N4', 'P2', 'R4', 'R3', 'R2', 'N1'])
    s.finish()
    return s


def power():
    s = S('FPGA core and auxiliary power', 'fpga-power.kicad_sch')
    s.notes(['VCCINT and VCCBRAM share the 1.0 V CORE rail; VCCAUX runs from the 1.8 V AUX18 LDO.',
             'Place the 100n caps on the back side under the BGA, C1021 (4u7) next to it as local bulk.'])
    s.box(15.24, 33.02, 284.48, 165.1, 'XC7S25 supply pins')
    X, Y = 215.9, 104.14
    _unit(s, 5, (X, Y), tpos='br')
    nm = {}
    for pp in s.parts[('U10', 5)].ls.pins:
        if pp['unit'] == 5:
            nm.setdefault(pp['name'], []).append(s.P('U10', pp['num'], 5))
    core = sorted(nm['VCCINT'] + nm['VCCBRAM'], key=lambda p: p[1])
    aux = sorted(nm['VCCAUX'], key=lambda p: p[1])
    gnd = sorted(nm['GND'], key=lambda p: p[1])
    xc = core[0][0] - 5.08
    for p in core:
        s.wire(p, (xc, p[1]))
    yc = core[0][1] - 12.7
    s.wire((xc, core[-1][1]), (xc, yc))
    caps = ['C1001', 'C1002', 'C1003', 'C1004', 'C1005', 'C1006', 'C1007', 'C1008', 'C1009', 'C1010', 'C1021']
    x0 = xc - 10.16
    xl = x0 - (len(caps) - 1) * 12.7 - 7.62
    s.wire((xc, yc), (xl, yc)); s.rail('CORE', (xl, yc))
    for i, c in enumerate(caps):
        s.decap(c, x0 - i * 12.7, yc)
    xa = xc - 7.62
    for p in aux:
        s.wire(p, (xa, p[1]))
    ya = aux[-1][1] + 12.7
    s.wire((xa, aux[0][1]), (xa, ya), (xa - 45.72, ya)); s.rail('AUX18', (xa - 45.72, ya))
    s.decap('C1011', xa - 12.7, ya); s.decap('C1012', xa - 25.4, ya)
    xg = gnd[0][0] + 5.08
    for p in gnd:
        s.wire(p, (xg, p[1]))
    s.wire((xg, gnd[0][1]), (xg, gnd[-1][1])); s.gnd((xg, gnd[-1][1]))
    s.finish()
    return s
