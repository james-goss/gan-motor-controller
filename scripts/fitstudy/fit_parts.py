"""Fit-study part list and placement for the 45 mm round board (rev A).

Single source of truth: the geometry checker and the KiCad build script both import PARTS.
Coordinates in mm from the board centre, y down (KiCad). rot in degrees (KiCad, CCW on screen).
side: 'F' top (away from motor) or 'B' bottom (faces motor). Both-side keep-outs use side 'FB'.
Each entry: (ref, value, footprint lib id, side, x, y, rot, courtyard w, courtyard h, height mm, note)
Courtyard sizes are approximations of the KiCad stock courtyards, used only by the checker.
"""
import math

R_BOARD = 22.5
PARTS = []

def rot_xy(x, y, phi):
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    return (x * c + y * s, -x * s + y * c)

ROUND = set()

def add(ref, value, fp, side, x, y, rot, cw, ch, h, note=''):
    PARTS.append(dict(ref=ref, value=value, fp=fp, side=side, x=round(x, 3), y=round(y, 3),
                      rot=round(rot % 360, 2), cw=cw, ch=ch, h=h, note=note,
                      round=fp in ROUND, edge_ok=fp in EDGE_OK))

# footprint shorthands: (lib id, courtyard w, courtyard h, height)
C0402 = ('Capacitor_SMD:C_0402_1005Metric', 1.9, 1.0, 0.55)
C0603 = ('Capacitor_SMD:C_0603_1608Metric', 3.0, 1.5, 0.9)
C0805 = ('Capacitor_SMD:C_0805_2012Metric', 3.4, 1.9, 1.35)
C1210 = ('Capacitor_SMD:C_1210_3225Metric', 4.6, 3.2, 2.5)
R0402 = ('Resistor_SMD:R_0402_1005Metric', 1.9, 1.0, 0.4)
R2512 = ('Resistor_SMD:R_2512_6332Metric', 7.9, 3.9, 0.7)
LED0402 = ('LED_SMD:LED_0402_1005Metric', 1.9, 1.0, 0.5)
LMG = ('gan_power:TI_VQFN-17_RAR0017B', 6.0, 5.0, 0.95)
VSSOP8 = ('Package_SO:VSSOP-8_3x3mm_P0.65mm', 5.4, 3.5, 1.1)
VSSOP8S = ('Package_SO:VSSOP-8_2.3x2mm_P0.5mm', 3.8, 2.6, 0.9)
TSSOP14 = ('Package_SO:TSSOP-14_4.4x5mm_P0.65mm', 7.3, 5.6, 1.2)
TSSOP16 = ('Package_SO:TSSOP-16_4.4x5mm_P0.65mm', 7.3, 5.6, 1.2)
MSOP10 = ('Package_SO:MSOP-10_3x3mm_P0.5mm', 5.4, 3.5, 1.1)
SOT23 = ('Package_TO_SOT_SMD:SOT-23', 3.4, 3.0, 1.1)
SOT235 = ('Package_TO_SOT_SMD:SOT-23-5', 3.6, 3.3, 1.1)
SOT236 = ('Package_TO_SOT_SMD:SOT-23-6', 3.6, 3.3, 1.1)
SOT563 = ('Package_TO_SOT_SMD:SOT-563', 2.3, 2.1, 0.6)
DSMB = ('Diode_SMD:D_SMB', 7.3, 4.4, 2.3)
L4X4 = ('Inductor_SMD:L_Bourns-SRN4018', 4.8, 4.8, 1.8)
L2X2 = ('Inductor_SMD:L_Taiyo-Yuden_MD-2020', 2.8, 2.6, 1.2)
QFN28 = ('Package_DFN_QFN:QFN-28-1EP_4x4mm_P0.4mm_EP2.6x2.6mm', 4.9, 4.9, 0.8)
VSON8 = ('Package_SON:VSON-8-1EP_3x3mm_P0.65mm_EP1.65x2.4mm', 3.8, 3.6, 1.0)
USON8 = ('Package_SON:Winbond_USON-8-1EP_3x2mm_P0.5mm_EP0.2x1.6mm', 2.7, 3.6, 0.6)
OSC3225 = ('Oscillator:Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm', 3.8, 3.2, 1.2)
XTAL3225 = ('Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm', 4.0, 3.4, 0.8)
BGA225 = ('Package_BGA:Xilinx_CSGA225', 13.6, 13.6, 1.4)
USBC = ('Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', 9.6, 8.2, 3.3)
WIRE16 = ('Connector_Wire:SolderWire-1.5sqmm_1x01_D1.7mm_OD3.9mm', 4.4, 4.4, 0.0)
PAD15 = ('TestPoint:TestPoint_Pad_D1.5mm', 2.0, 2.0, 0.0)
HOLE_M2 = ('MountingHole:MountingHole_2.2mm_M2_Pad', 4.9, 4.9, 0.0)
ROUND_FPS = None
TC2030 = ('Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical', 8.6, 4.6, 0.0)

ROUND.update({WIRE16[0], PAD15[0], HOLE_M2[0]})
EDGE_OK = {USBC[0]}

def P(ref, value, fpdef, side, x, y, rot=0, note=''):
    fp, cw, ch, h = fpdef
    add(ref, value, fp, side, x, y, rot, cw, ch, h, note)

def polar(r, deg):
    return (r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)))

# ------------------------------------------------------------------ bridges
# One cell per phase, built in a local frame: lu tangential, lv radial (outward positive).
# The cell is rotated so its local "up" points outward along angle theta.
# Top: GaN part, hot-loop caps, bulk caps, driver caps, shunt, phase pad.
# Bottom (outside the thermal patch): AND gate, pull-downs, INA241 right under its shunt.
BRIDGES = (('U', 1, 15.0, True), ('V', 2, 90.0, True), ('W', 3, 165.0, False))
R_BRIDGE = 12.5

def cell(name, k, theta, shunt):
    phi = math.degrees(math.atan2(-math.cos(math.radians(theta)), -math.sin(math.radians(theta))))
    cx, cy = polar(R_BRIDGE, theta)
    def L(ref, value, fpdef, lu, lv, lrot=0, side='F', note=''):
        dx, dy = rot_xy(lu, -lv, phi)
        P(ref, value, fpdef, side, cx + dx, cy + dy, phi + lrot, note)
    n = k * 100
    L('U%d' % (n + 1), 'LMG2100R044', LMG, 0, 0, 180, note='GaN half-bridge, logic pins face the centre')
    L('C%d' % (n + 4), '100n 100V', C0402, -2.0, 3.5, 90)
    L('C%d' % (n + 5), '100n 100V', C0402, -0.8, 3.5, 90)
    L('C%d' % (n + 6), '1u 50V', C0603, 1.7, 3.4, 0)
    L('C%d' % (n + 9), '10u 50V', C1210, -2.6, 6.1, 0)
    L('C%d' % (n + 10), '10u 50V', C1210, 2.0, 6.1, 0)
    L('C%d' % (n + 3), '100n boot', C0402, -3.5, 0.0, 90)
    L('C%d' % (n + 1), '100n', C0402, 1.5, -3.2, 0)
    L('C%d' % (n + 2), '1u', C0402, 1.5, -4.3, 0)
    L('U%d' % (n + 2), 'SN74LVC2G08', VSSOP8S, -0.6, -4.3, 0, side='B')
    L('R%d' % (n + 1), '10k', R0402, -2.9, -6.5, 0, side='B')
    L('R%d' % (n + 2), '10k', R0402, -0.8, -6.5, 0, side='B')
    L('C%d' % (n + 8), '100n', C0402, 1.9, -4.6, 90, side='B')
    if shunt:
        L('R%d' % (n + 10), '1m 2512', R2512, 6.2, -0.7, 90)
        L('U%d' % (n + 3), 'INA241A3', VSSOP8, 6.2, -2.6, 90, side='B', note='right under its shunt')
        L('C%d' % (n + 11), '100n', C0402, 8.5, -2.6, 90, side='B')
        L('R%d' % (n + 11), '22R', R0402, 3.6, -6.4, 90, side='B')
        L('C%d' % (n + 12), '1n C0G', C0402, 4.7, -6.4, 90, side='B')
    L('J%d' % (n + 1), 'PHASE_' + name, WIRE16, 6.7, 5.6, 0, side='FB', note='16 AWG motor lead')

for b in BRIDGES:
    cell(*b)

# ------------------------------------------------------------------ FPGA (top, upper half)
FX, FY = 0.0, -10.2
P('U10', 'XC7S25-1CSGA225I', BGA225, 'F', FX, FY, 0, note='13 x 13 mm, 0.8 mm BGA')
k = 1
for i in range(4):
    for j in range(5):
        P('C%d' % (1000 + k), '100n', C0402, 'B', FX - 4.5 + i * 3.0, FY - 4.6 + j * 2.3, 0); k += 1
P('C1021', '4u7', C0603, 'B', FX - 3.0, FY - 6.4, 0)
P('C1022', '4u7', C0603, 'B', FX + 3.0, FY - 6.4, 0)

# ------------------------------------------------------------------ top centre: ADC + reference (quiet zone over the encoder)
P('U20', 'ADS7853', TSSOP16, 'F', 0.0, -0.2, 0)
P('U21', 'REF3030', SOT23, 'F', 2.6, 4.4, 0)
P('C20', '1u', C0402, 'F', -1.4, 3.4, 0)
P('C21', '10u', C0603, 'F', -1.3, 4.7, 0)

# ------------------------------------------------------------------ upper right: power input
P('J1', 'VBUS', WIRE16, 'FB', *polar(20.0, 305.0), note='16 AWG supply lead')
P('J2', 'GND', WIRE16, 'FB', *polar(20.0, 334.0), note='16 AWG supply lead')
P('D1', 'SMBJ30A', DSMB, 'F', 9.8, -10.0, 90)
P('C1', '10u 50V', C1210, 'F', 14.9, -12.6, 45)
P('R1', '1m 2512 DC link', R2512, 'F', 14.6, -4.0, 0)
P('C2', '10u 50V', C1210, 'F', 8.4, -3.6, 90)
P('U4', 'TLV3201 OC comp', SOT235, 'B', 11.8, -2.4, 0)

# ------------------------------------------------------------------ upper left: USB-C, CAN pads
ux, uy = polar(17.9, 220.0)
P('J3', 'USB-C', USBC, 'F', ux, uy, 220 + 90 + 180, note='right-angle; opening must face outward')
for kk, (pu, pv) in enumerate(((-4.32, 2.1), (4.32, 2.1), (-4.32, -2.1), (4.32, -2.1))):
    dx, dy = rot_xy(pu, pv, 220 + 90 + 180)
    add('KO%d' % (kk + 1), 'USB-C shell peg keep-out', None, 'B', ux + dx, uy + dy, 220 + 90 + 180, 1.8, 2.8, 0)
    PARTS[-1]['edge_ok'] = True
P('J4', 'CAN_H', PAD15, 'FB', *polar(20.9, 239.0))
P('J5', 'CAN_L', PAD15, 'FB', *polar(20.9, 245.0))
P('J6', 'CAN_GND', PAD15, 'FB', *polar(20.9, 251.0))
P('JP1', 'CAN term', R0402, 'B', *polar(18.4, 246.0), rot=90 - 246.0)
P('U48', 'TCAN1044 CAN', VSON8, 'B', *polar(15.6, 236.0), rot=0)

# ------------------------------------------------------------------ mounting holes
for i, ang in enumerate((52.5, 127.5, 271.0)):
    P('H%d' % (i + 1), 'M2', HOLE_M2, 'FB', *polar(19.7, ang))

# ------------------------------------------------------------------ bottom: encoder at dead centre
P('U30', 'AS5047P', TSSOP14, 'B', 0.0, 0.0, 0, note='on axis, over the shaft magnet')
P('C30', '100n', C0402, 'B', -1.2, 3.4, 0)
P('C31', '1u', C0402, 'B', 1.2, 3.4, 0)

# ------------------------------------------------------------------ bottom right: 5 V gate-driver buck, 3V3 buck, 1V0 buck
P('U40', 'VBUS->5V buck 60V', SOT236, 'B', 9.4, -8.8, 90)
P('L40', '10u', L4X4, 'B', 12.6, -11.4, 0)
P('C40', '1u 50V', C0805, 'B', 9.0, -12.6, 90)
P('C41', '22u', C0805, 'B', 15.2, -12.6, 45)
P('U42', '3V3 buck', SOT563, 'B', 12.4, -6.4, 0)
P('L42', '2u2', L2X2, 'B', 15.4, -5.6, 0)
P('U43', '1V0 buck', SOT563, 'B', 6.4, -18.6, 0)
P('L43', '1u', L2X2, 'B', 9.2, -18.4, 30)

# ------------------------------------------------------------------ top left (free area beside the FPGA): slow ADC, 5 V OR, 1V8 LDO, clock
P('U49', 'ADS1115', MSOP10, 'F', -13.0, -3.2, 0)
P('U41', '5V OR (ideal diode)', SOT235, 'F', -9.8, -6.2, 0)
P('U44', '1V8 LDO', SOT235, 'F', -13.6, -7.0, 0)
P('Y1', '100 MHz osc', OSC3225, 'F', -9.2, -2.0, 0)

# ------------------------------------------------------------------ bottom left: flash, USB bridge
P('U45', 'W25Q64JV flash (2 x 3 mm)', USON8, 'F', -4.8, 5.4, 0)
P('U46', 'CH347F', QFN28, 'B', -13.4, -11.6, 0)
P('Y2', 'crystal (if needed)', XTAL3225, 'B', -9.4, -9.6, 90)
P('U47', 'USBLC6-2SC6', SOT236, 'B', -10.6, -10.6, 0)

# ------------------------------------------------------------------ bottom, between bridges U and V: JTAG pogo pads, LEDs
jx, jy = polar(14.0, 52.5)
P('J7', 'JTAG pogo (TC2030)', TC2030, 'B', -12.8, -4.6, 90)
P('D10', 'LED PWR', LED0402, 'B', *polar(16.8, 72.0), rot=0)
P('D11', 'LED DONE', LED0402, 'B', *polar(16.8, 77.0), rot=0)
P('D12', 'LED FAULT', LED0402, 'B', *polar(16.8, 33.0), rot=0)
