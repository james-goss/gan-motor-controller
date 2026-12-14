import os as _os
FX = float(_os.environ.get('FX', '0.75')); FY = float(_os.environ.get('FY', '-11.6'))
# ---- anchors
P('U10', FX, FY, 0)
for i, a in enumerate((37.0, 143.0, 270.0)):  # H1 4-5 o'clock, H2 7-8, H3 12
    P('H%d' % (i + 1), *polar(22.3, a))
# encoder, dead centre of the bottom
P('U30', 0.0, 0.0, 0); P('C30', -1.2, 3.6, 0); P('C31', 1.2, 3.6, 0)
# FPGA decoupling: 4 x 5 grid in the BGA shadow, 2 bulk caps above it
k = 1
for i in range(4):
    for j in range(5):
        P('C%d' % (1000 + k), FX - 3.75 + 2.5 * i, FY - 5.2 + 2.3 * j, 0); k += 1
P('C1021', FX - 2.5, FY - 7.3, 0); P('C1022', FX + 2.5, FY - 7.3, 0)
# ---- top centre: phase-current ADC + reference (quiet, over the encoder)
P('U20', 0.3, 1.0, 0); P('U21', 0.3, 6.3, 0); P('C20', -2.7, 6.3, 90); P('C21', 3.5, 6.3, 90)
# ---- 4-5 o'clock: power in. Leads either side of H1, TVS + DC-link shunt + 2 bus caps in rows
P('J1', *polar(22.3, 22.0)); P('J2', *polar(22.3, 52.0))
P('D1', 12.0, 8.0, 0); P('R1', 9.8, 13.2, 0); P('C1', 7.2, 5.4, 0); P('C2', 12.4, 4.4, 0)
# bottom under it: comparator, 5 V gate-drive buck, status LEDs
P('U4', 7.0, 6.0, 0); P('U40', 11.0, 8.0, 0); P('L40', 14.5, 9.5, 0); P('C40', 11.0, 11.5, 0); P('C41', 14.5, 13.5, 0)
P('D10', 8.0, 18.0, 90); P('D11', 9.5, 18.0, 90); P('D12', 11.0, 18.0, 90)
# ---- 1-2 o'clock: USB-C (top) with its ESD; USB bridge + crystal underneath
P('J3', *polar(21.5, 316.0), 90 - 316)
P('U47', 9.5, -11.0, 90); P('U46', 12.5, -14.0, 0); P('Y2', 9.0, -19.0, 0)
# ---- 10-11 o'clock: FPGA support (top): flash, clock, 1V8 LDO; core + 3V3 bucks underneath
P('U45', -9.5, -17.0, 90); P('Y1', -9.5, -12.5, 90); P('U44', -13.0, -16.0, 90)
P('U43', -6.0, -19.5, 0); P('L43', -9.5, -19.5, 0); P('U42', -12.0, -14.0, 0); P('L42', -14.5, -17.0, 0)
# ---- 7-8 o'clock (top): 5 V OR, slow ADC; CAN on the rim; JTAG pads underneath
P('U41', -12.5, 7.5, 0); P('U49', -12.5, 11.5, 0)
for n, a in zip(('J4', 'J5', 'J6'), (118.0, 124.0, 130.0)):
    P(n, *polar(22.3, a))
P('U48', -13.0, 14.5, 0); P('JP1', -10.0, 18.0, 0); P('J7', -12.5, 8.5, 0)
