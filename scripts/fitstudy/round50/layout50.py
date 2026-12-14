"""Structured 50 mm layout: three identical bridge cells at 120 deg, FPGA at 12 o'clock,
USB at 9 o'clock, power in at 3 o'clock, holes at 4, 8 and 12 o'clock."""
import json, math, sys
pass
def rot_xy(x, y, d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); return (x*c + y*s, -x*s + y*c)
def polar(r, d): return (r*math.cos(math.radians(d)), r*math.sin(math.radians(d)))
PL = {}
def P(ref, x, y, rot=0): PL[ref] = [round(x, 3), round(y, 3), rot % 360]
R_B = float(__import__('os').environ.get('RB', '15.3'))
# cell: (ref suffix, lu, lv, local rot). lv points outward, lu tangential.
CELL = [
    ('U1', 0, 0, 180),                       # LMG2100
    ('C4', -2.0, 4.3, 90), ('C5', -0.9, 4.3, 90), ('C6', 1.4, 4.1, 0),   # hot loop
    ('C9', -2.75, 7.0, 0), ('C10', 1.85, 7.0, 0),                       # 2 x 10u 1210 bulk
    ('C3', -3.35, 0.0, 90),                   # bootstrap
    ('C1', 1.5, -3.8, 0), ('C2', 1.5, -4.85, 0),                        # VCC caps
    ('U2', -0.5, -5.2, 0), ('R1', -2.9, -7.07, 0), ('R2', -0.9, -7.07, 0), ('C8', 2.4, -5.2, 90),  # bottom: AND gate
    ('R10', 5.0, -0.3, 90),                   # 1 mOhm 2512 inline shunt
    ('J1', 6.1, 5.5, 0),                      # phase lead pad
    ('U3', 6.0, -4.0, 90), ('C11', 8.3, -4.0, 90), ('R11', 8.3, -6.2, 90), ('C12', 9.4, -6.2, 90),  # bottom: INA241
]
DELTA = float(__import__('os').environ.get('DELTA', '0'))
_E=__import__('os').environ
CELLS = [(1, float(_E.get('TU', 344.0))), (2, float(_E.get('TV', 90.0))), (3, float(_E.get('TW', 196.0)))]   # U at 2 o'clock, V at 6, W at 10
def cell(k, th):
    phi = math.degrees(math.atan2(-math.cos(math.radians(th)), -math.sin(math.radians(th))))
    cx, cy = polar(R_B, th)
    for suf, lu, lv, lr in CELL:
        ref = suf[0] + str(k*100 + int(suf[1:]))
        dx, dy = rot_xy(lu, -lv, phi)
        P(ref, cx + dx, cy + dy, phi + lr)
for k, th in CELLS: cell(k, th)
