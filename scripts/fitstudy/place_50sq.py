"""Fit study rev B: 50 x 50 mm rounded square (R5 corners), 6 layers, parts on both sides.

Writes hardware/fit-study/placement.json, zones.json and board.json; build_kicad.py turns them into
the KiCad board. Plain Python 3, no dependencies.

Coordinates: mm from the board centre (the motor shaft axis), y down (KiCad), rot in degrees
CCW as seen from the top (KiCad). Sizes (cw, ch) are the real KiCad courtyards at rot 0.

Layout, seen from the top (y down):
  top band     FPGA in the middle; USB-C, its ESD, the 1V8 LDO, 5 V OR, clock and slow ADC on the
               left; supply leads, TVS, DC-link shunt and input caps on the right
  middle band  ADC + reference + flash on top; the encoder on the bottom, on the shaft axis
  bottom band  the three half-bridges side by side (W, V, U), each laid out the same way:
               GaN in the middle, logic pins up (toward the FPGA), hot-loop caps and bulk caps
               below it, the shunt and phase lead on its right, the lead at the board edge.
               Under each bridge, on the bottom: bare copper thermal patch onto the actuator.
"""
import json, os, math

OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'hardware', 'fit-study')
SIZE, CORNER_R = 50.0, 5.0

# (lib id, courtyard w, courtyard h at rot 0, height mm)
C0402 = ('Capacitor_SMD:C_0402_1005Metric', 1.9, 1.02, 0.55)
C0603 = ('Capacitor_SMD:C_0603_1608Metric', 3.04, 1.56, 0.9)
C0805 = ('Capacitor_SMD:C_0805_2012Metric', 3.5, 2.04, 1.35)
C1210 = ('Capacitor_SMD:C_1210_3225Metric', 4.7, 3.3, 2.5)
R0402 = ('Resistor_SMD:R_0402_1005Metric', 1.94, 1.04, 0.4)
R2512 = ('Resistor_SMD:R_2512_6332Metric', 7.76, 3.96, 0.7)
LED0402 = ('LED_SMD:LED_0402_1005Metric', 1.94, 1.04, 0.5)
LMG = ('gan_power:TI_VQFN-17_RAR0017B', 5.58, 6.58, 0.95)
VSSOP8 = ('Package_SO:VSSOP-8_3x3mm_P0.65mm', 6.46, 3.58, 1.1)
VSSOP8S = ('Package_SO:VSSOP-8_2.3x2mm_P0.5mm', 4.66, 2.58, 0.9)
TSSOP14 = ('Package_SO:TSSOP-14_4.4x5mm_P0.65mm', 7.8, 5.58, 1.2)
TSSOP16 = ('Package_SO:TSSOP-16_4.4x5mm_P0.65mm', 7.8, 5.58, 1.2)
MSOP10 = ('Package_SO:MSOP-10_3x3mm_P0.5mm', 6.3, 3.58, 1.1)
SOT23 = ('Package_TO_SOT_SMD:SOT-23', 3.96, 3.5, 1.1)
SOT235 = ('Package_TO_SOT_SMD:SOT-23-5', 4.2, 3.5, 1.1)
SOT236 = ('Package_TO_SOT_SMD:SOT-23-6', 4.2, 3.5, 1.1)
SOT563 = ('Package_TO_SOT_SMD:SOT-563', 2.5, 1.98, 0.6)
DSMB = ('Diode_SMD:D_SMB', 7.38, 4.58, 2.3)
L4X4 = ('Inductor_SMD:L_Bourns-SRN4018', 5.16, 4.58, 1.8)
L2X2 = ('Inductor_SMD:L_Taiyo-Yuden_MD-2020', 2.68, 2.68, 1.2)
QFN28 = ('Package_DFN_QFN:QFN-28-1EP_4x4mm_P0.4mm_EP2.4x2.4mm', 5.3, 5.3, 0.8)
VSON8 = ('Package_SON:VSON-8-1EP_3x3mm_P0.65mm_EP1.65x2.4mm', 4.34, 3.58, 1.0)
USON8 = ('Package_SON:Winbond_USON-8-1EP_3x2mm_P0.5mm_EP0.2x1.6mm', 4.34, 2.58, 0.6)
OSC3225 = ('Oscillator:Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm', 4.3, 3.58, 1.2)
XTAL3225 = ('Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm', 4.3, 3.58, 0.8)
BGA225 = ('Package_BGA:Xilinx_CSGA225', 15.08, 15.08, 1.4)
USBC = ('Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', 10.74, 9.52, 3.3)
WIRE16 = ('Connector_Wire:SolderWire-1.5sqmm_1x01_D1.7mm_OD3.9mm', 5.5, 5.0, 0.0)
PAD15 = ('TestPoint:TestPoint_Pad_D1.5mm', 2.6, 2.6, 0.0)
HOLE_M2 = ('MountingHole:MountingHole_2.2mm_M2_Pad', 5.0, 5.0, 0.0)
TC2030 = ('Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical', 7.08, 4.08, 0.0)

ROUND = {WIRE16[0], PAD15[0], HOLE_M2[0]}
PARTS = []


def P(ref, value, fpdef, side, x, y, rot=0, note=''):
    fp, cw, ch, h = fpdef
    PARTS.append(dict(ref=ref, value=value, fp=fp, side=side, x=round(x, 3), y=round(y, 3),
                      rot=round(rot % 360, 2), cw=cw, ch=ch, h=h, note=note,
                      round=fp in ROUND, edge_ok=fp == USBC[0]))


# ------------------------------------------------------------------ half-bridges (bottom band)
GY = 13.0                       # GaN centre row
PITCH = 15.5
BRIDGES = (('W', 3, -18.6, False), ('V', 2, -3.1, True), ('U', 1, 12.4, True))
THERMAL = []

for name, k, cx, shunt in BRIDGES:
    n = k * 100
    P('U%d' % (n + 1), 'LMG2100R044', LMG, 'F', cx, GY, 0, note='GaN half-bridge, logic pins up (toward the FPGA)')
    # hot loop: right under the power pads
    P('C%d' % (n + 4), '100n 100V', C0402, 'F', cx - 2.0, GY + 4.91, 90)
    P('C%d' % (n + 5), '100n 100V', C0402, 'F', cx - 0.8, GY + 4.91, 90)
    P('C%d' % (n + 6), '1u 50V', C0603, 'F', cx + 0.9, GY + 4.91, 90)
    P('C%d' % (n + 9), '10u 50V', C1210, 'F', cx - 2.4, GY + 8.18, 0)
    P('C%d' % (n + 10), '10u 50V', C1210, 'F', cx + 2.4, GY + 8.18, 0)
    # bootstrap and driver supply caps
    P('C%d' % (n + 3), '100n boot', C0402, 'F', cx + 3.4, GY, 90)
    P('C%d' % (n + 1), '100n', C0402, 'F', cx + 1.5, GY - 3.9, 0)
    P('C%d' % (n + 2), '1u', C0402, 'F', cx + 1.5, GY - 5.0, 0)
    # bottom, above the thermal patch: AND gate (shoot-through lock-out), pull-downs
    P('U%d' % (n + 2), 'SN74LVC2G08', VSSOP8S, 'B', cx, GY - 5.6, 0)
    # the W cell's left pull-down moves right: its left side is the mounting hole H3
    P('R%d' % (n + 1), '10k', R0402, 'B', cx + (3.2 if name == 'W' else -1.1), GY - 7.6, 0)
    P('R%d' % (n + 2), '10k', R0402, 'B', cx + 1.1, GY - 7.6, 0)
    P('C%d' % (n + 8), '100n', C0402, 'B', cx + 3.2, GY - 5.6, 90)
    if shunt:
        P('R%d' % (n + 10), '1m 2512', R2512, 'F', cx + 6.88, GY, 90, note='phase shunt, in the SW -> lead path')
        P('U%d' % (n + 3), 'INA241A3', VSSOP8, 'B', cx + 7.1, GY, 90, note='right under its shunt')
        P('C%d' % (n + 11), '100n', C0402, 'B', cx + 7.1, GY + 3.84, 0)
        P('R%d' % (n + 11), '22R', R0402, 'B', cx + 6.0, GY - 4.8, 0)
        P('C%d' % (n + 12), '1n C0G', C0402, 'B', cx + 8.1, GY - 4.8, 0)
    P('J%d' % (n + 1), 'PHASE_' + name, WIRE16, 'FB', cx + 7.65, GY + 7.1, 0, note='16 AWG motor lead')
    # thermal patch under GaN + hot loop + bulk caps, clipped to the board
    x0, x1 = max(cx - 5.25, -23.5), cx + 5.25
    y0, y1 = GY - 3.79, 22.8
    THERMAL.append(dict(name='THERMAL_' + name, kind='copper', layer='B',
                        pts=[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]))

# ------------------------------------------------------------------ FPGA (top, upper middle)
FX, FY = 0.0, -12.5
P('U10', 'XC7S25-1CSGA225I', BGA225, 'F', FX, FY, 0, note='13 x 13 mm, 0.8 mm BGA')
k = 1
for i in range(4):
    for j in range(5):
        P('C%d' % (1000 + k), '100n', C0402, 'B', FX - 4.5 + i * 3.0, FY - 4.6 + j * 2.3, 0); k += 1
P('C1021', '4u7', C0603, 'B', FX - 3.0, FY - 6.4, 0)
P('C1022', '4u7', C0603, 'B', FX + 3.0, FY - 6.4, 0)

# ------------------------------------------------------------------ middle: ADC, reference, flash (top); encoder (bottom)
P('U20', 'ADS7853', TSSOP16, 'F', 0.0, 1.0, 0)
P('U21', 'REF3030', SOT23, 'F', 6.2, 1.0, 0)
P('C20', '1u', C0402, 'F', 6.2, 3.8, 0)
P('C21', '10u', C0603, 'F', 6.2, -1.8, 0)
P('U45', 'W25Q64JV flash (2 x 3 mm)', USON8, 'F', -6.5, 4.5, 0)
P('U30', 'AS5047P', TSSOP14, 'B', 0.0, 0.0, 0, note='on axis, over the shaft magnet')
P('C30', '100n', C0402, 'B', -1.2, 3.4, 0)
P('C31', '1u', C0402, 'B', 1.2, 3.4, 0)

# ------------------------------------------------------------------ top right: power input
P('J1', 'VBUS', WIRE16, 'FB', 21.0, -12.0, note='16 AWG supply lead')
P('J2', 'GND', WIRE16, 'FB', 21.0, -5.5, note='16 AWG supply lead')
P('D1', 'SMBJ30A', DSMB, 'F', 10.3, -16.5, 90)
P('C1', '10u 50V', C1210, 'F', 14.8, -16.0, 90)
P('R1', '1m 2512 DC link', R2512, 'F', 14.8, -9.5, 90)
P('C2', '10u 50V', C1210, 'F', 9.6, -10.2, 90)
# bottom right: bucks, OC comparator
P('U40', 'VBUS->5V buck 60V', SOT236, 'B', 10.5, -13.3, 0)
P('L40', '10u', L4X4, 'B', 10.5, -17.6, 0)
P('C40', '1u 50V', C0805, 'B', 14.4, -13.3, 90)
P('C41', '22u', C0805, 'B', 14.4, -17.6, 90)
P('U42', '3V3 buck', SOT563, 'B', 9.4, -9.4, 0)
P('L42', '2u2', L2X2, 'B', 12.6, -9.4, 0)
P('U43', '1V0 buck', SOT563, 'B', 9.4, -6.2, 0)
P('L43', '1u', L2X2, 'B', 12.6, -6.2, 0)
P('U4', 'TLV3201 OC comp', SOT235, 'B', 16.2, -9.0, 90)
P('D10', 'LED PWR', LED0402, 'B', 6.0, -22.6, 0)
P('D11', 'LED DONE', LED0402, 'B', 8.4, -22.6, 0)
P('D12', 'LED FAULT', LED0402, 'B', 10.8, -22.6, 0)

# ------------------------------------------------------------------ top left: USB-C (opening out of the left edge), support parts
P('J3', 'USB-C', USBC, 'F', -21.2, -12.0, 270, note='right-angle; opening faces -x, 0.15 mm past the edge')
P('U47', 'USBLC6-2SC6', SOT236, 'F', -11.8, -21.5, 0)
P('U44', '1V8 LDO', SOT235, 'F', -11.8, -17.5, 0)
P('U41', '5V OR (ideal diode)', SOT235, 'F', -11.8, -13.6, 0)
P('Y1', '100 MHz osc', OSC3225, 'F', -11.8, -9.7, 0)
P('U49', 'ADS1115', MSOP10, 'F', -11.8, -5.8, 0)
# bottom left: USB bridge, crystal, CAN
P('U46', 'CH347F', QFN28, 'B', -11.5, -12.0, 0)
P('Y2', 'crystal (if needed)', XTAL3225, 'B', -11.5, -17.5, 0)
P('U48', 'TCAN1044 CAN', VSON8, 'B', -17.0, -1.8, 90)
P('JP1', 'CAN term', R0402, 'B', -19.7, -1.8, 90)
P('J4', 'CAN_H', PAD15, 'FB', -22.6, -4.8)
P('J5', 'CAN_L', PAD15, 'FB', -22.6, -1.8)
P('J6', 'CAN_GND', PAD15, 'FB', -22.6, 1.2)
P('J7', 'JTAG pogo (TC2030)', TC2030, 'B', -11.4, 1.6, 0, note='top side above it kept clear for the alignment pins')

# ------------------------------------------------------------------ mounting holes: top corners, mid-sides above the bridges
for i, (x, y) in enumerate(((-20.5, -20.5), (20.5, -20.5), (-20.5, 4.7), (20.5, 4.7))):
    P('H%d' % (i + 1), 'M2', HOLE_M2, 'FB', x, y)

ZONES = THERMAL + [dict(name='ENCODER_KEEPOUT', layer='B', kind='keepout_footprints', circle=[0, 0, 4.8],
                        except_refs=['U30', 'C30', 'C31'])]

if __name__ == '__main__':
    json.dump(PARTS, open(os.path.join(OUT, 'placement.json'), 'w'), indent=1)
    json.dump(ZONES, open(os.path.join(OUT, 'zones.json'), 'w'), indent=1)
    json.dump(dict(shape='rounded_square', size=SIZE, corner_r=CORNER_R),
              open(os.path.join(OUT, 'board.json'), 'w'), indent=1)
    print(len(PARTS), 'parts written')
