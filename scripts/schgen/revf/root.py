"""Root sheet: block diagram of the Rev F controller."""
from base import S, G
from sheets_bridge import bridge
from sheets_power import power_input, logic_rails
from sheets_sense import current_sense, encoder, trip
from sheets_io import can_leds, usb_jtag
from sheets_fpga import config, io, power

ADC = 'ADC{CS CLK DI A B}'
ENC = 'ENC{CS CLK DI DO}'
JTAG = 'JTAG{TCK TMS TDI TDO}'
PWM = 'PWM{U_H U_L V_H V_L W_H W_L}'


def build(variant):
    r = S('Rev F GaN motor controller (%s)' % ('LMG2100R026' if variant == '026' else 'LMG2100R044'),
          'Rev-F-%s.kicad_sch' % variant, paper='A3')
    subs = {}
    sheets = []

    def add(sh, name, at, size, pins, page):
        su, locs = r.sheet(sh.file, name, at, size, pins, str(page))
        subs.setdefault(sh.file, []).append(('/%s/%s' % (r.uuid, su), lambda x: x))
        sheets.append(sh)
        for p in locs.values():
            r.anchors.append(p)
        return locs

    L = lambda n, sh, off: (n, sh, 'left', off)
    R = lambda n, sh, off: (n, sh, 'right', off)

    # ---------------- column 1: power ----------------
    pin = add(power_input(), 'Power input', (25.4, 30.48), (45.72, 20.32), [R('I_BUS', 'output', 10.16)], 2)
    add(logic_rails(), 'Logic rails', (25.4, 66.04), (45.72, 20.32), [], 3)

    # ---------------- column 2: protection, CAN, USB ----------------
    tp = add(trip(), 'Trip and telemetry', (101.6, 30.48), (50.8, 45.72),
             [L('I_BUS', 'input', 10.16), R('ARM', 'input', 7.62), R('RUN', 'input', 12.7), R('OC_OK', 'output', 17.78),
              R('SDA', 'bidirectional', 22.86), R('SCL', 'bidirectional', 27.94), R('TRIPPED', 'output', 33.02),
              R('ENABLE', 'output', 38.1)], 4)
    cp = add(can_leds(), 'CAN and LEDs', (101.6, 91.44), (50.8, 30.48),
             [R('TRIPPED', 'input', 5.08), R('CAN_TX', 'input', 10.16), R('CAN_RX', 'output', 15.24),
              R('STBY', 'input', 20.32), R('HEART', 'input', 25.4)], 5)
    up = add(usb_jtag(), 'USB and JTAG', (101.6, 137.16), (50.8, 25.4),
             [R('UART_RX', 'output', 7.62), R('UART_TX', 'input', 12.7), R(JTAG, 'bidirectional', 17.78)], 6)

    # ---------------- column 3: FPGA ----------------
    fp = add(io(), 'FPGA IO', (190.5, 30.48), (45.72, 129.54),
             [L('ARM', 'output', 7.62), L('RUN', 'output', 12.7), L('OC_OK', 'input', 17.78), L('SDA', 'bidirectional', 22.86),
              L('SCL', 'bidirectional', 27.94), L('TRIPPED', 'input', 33.02),
              L('CAN_TX', 'output', 71.12), L('CAN_RX', 'input', 76.2), L('STBY', 'output', 81.28), L('HEART', 'output', 86.36),
              L('UART_RX', 'input', 114.3), L('UART_TX', 'output', 119.38),
              R(PWM, 'output', 2.54), R(ADC, 'bidirectional', 101.6), R(ENC, 'bidirectional', 119.38)], 7)
    cf = add(config(), 'FPGA config', (190.5, 172.72), (45.72, 20.32), [L(JTAG, 'bidirectional', 10.16)], 8)
    add(power(), 'FPGA power', (25.4, 101.6), (45.72, 20.32), [], 9)

    # ---------------- column 4: bridges and encoder ----------------
    br = {}
    for i, ph in enumerate('UVW'):
        pins = [L('%s_H' % ph, 'input', 7.62), L('%s_L' % ph, 'input', 12.7), L('ENABLE', 'input', 17.78)]
        if ph != 'W':
            pins += [R('SW_%s' % ph, 'output', 7.62), R('PH_%s' % ph, 'output', 12.7)]
        br[ph] = add(bridge(ph), 'Phase %s half-bridge' % ph, (279.4, 30.48 + i * 35.56), (45.72, 25.4), pins, 10 + i)
    en = add(encoder(), 'Encoder', (279.4, 142.24), (45.72, 15.24), [L(ENC, 'bidirectional', 7.62)], 13)

    # ---------------- column 5: current sensing ----------------
    cs = add(current_sense(), 'Current sensing', (345.44, 30.48), (45.72, 55.88),
             [L('SW_U', 'input', 7.62), L('PH_U', 'input', 12.7), L('SW_V', 'input', 43.18), L('PH_V', 'input', 48.26),
              L(ADC, 'bidirectional', 53.34)], 14)

    # ---------------- wiring ----------------
    r.wire(pin['I_BUS'], tp['I_BUS'])
    for n in ('ARM', 'RUN', 'OC_OK', 'SDA', 'SCL', 'TRIPPED'):
        r.wire(tp[n], fp[n])
    for n in ('CAN_TX', 'CAN_RX', 'STBY', 'HEART'):
        r.wire(cp[n], fp[n])
    # TRIPPED also drives the fault LED
    xt = 165.1
    r.wire((xt, tp['TRIPPED'][1]), (xt, cp['TRIPPED'][1]), cp['TRIPPED'])
    r.wire(up['UART_RX'], fp['UART_RX'])
    r.wire(up['UART_TX'], fp['UART_TX'])
    # ENABLE fans out to the three bridges by label
    e = tp['ENABLE']
    r.wire(e, (e[0] + 5.08, e[1])); r.lbl('ENABLE', (e[0] + 5.08, e[1]))
    for ph in 'UVW':
        p = br[ph]['ENABLE']
        r.wire((p[0] - 12.7, p[1]), p); r.lbl('ENABLE', (p[0] - 12.7, p[1]))
    # JTAG bus: USB bridge to configuration bank
    j1, j2 = up[JTAG], cf[JTAG]
    r.bus(j1, (170.18, j1[1]), (170.18, j2[1]), j2)
    r.lbl(JTAG, (j1[0] + 2.54, j1[1]))
    # PWM bus to the three bridges
    pp = fp[PWM]
    bx = 254.0
    ys = []
    for ph in 'UVW':
        for side in 'HL':
            p = br[ph]['%s_%s' % (ph, side)]
            r.bus_entry((bx, round(p[1] - 2.54, 4)), (2.54, 2.54))
            r.wire((bx + 2.54, p[1]), p)
            r.lbl('PWM.%s_%s' % (ph, side), (bx + 3.81, p[1]))
            ys.append(round(p[1] - 2.54, 4))
    r.bus(pp, (bx, pp[1]))
    r.bus((bx, min(ys + [pp[1]])), (bx, max(ys)))
    r.lbl(PWM, (bx, 96.52), rot=90)
    # SW / PH Kelvin taps to the current amplifiers
    for ph in 'UV':
        for n in ('SW_' + ph, 'PH_' + ph):
            r.wire(br[ph][n], cs[n])
    # ADC bus to the current-sense sheet, routed under the bridges
    a1, a2 = fp[ADC], cs[ADC]
    r.bus(a1, (337.82, a1[1]), (337.82, a2[1]), a2)
    r.lbl(ADC, (a1[0] + 2.54, a1[1]))
    # encoder bus
    r.bus(fp[ENC], en[ENC])
    r.lbl(ENC, (fp[ENC][0] + 2.54, fp[ENC][1]))

    r.notes(['Supply rails (VIN, BUS, GATE5, SYS5, USB5, V33, CORE, AUX18) reach every sheet as power symbols; only signals are drawn here.',
             'Buses: PWM = six gate-drive lines, ADC = phase-current ADC SPI, ENC = encoder SPI, JTAG = FPGA programming.',
             'ENABLE (trip latch AND RUN) goes to all three gate-inhibit gates by net label.'],
            at=(17.78, 248.92))
    r.finish()
    return sheets, r, subs
