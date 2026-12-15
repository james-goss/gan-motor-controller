"""Run after phase_loss.py. Sensitivity cases only, no measured thermal constants."""
from pathlib import Path
import csv
import math

root = Path(__file__).resolve().parent
with (root/'Phase-loss.csv').open() as fp:
    paths = [r for r in csv.DictReader(fp) if float(r['pitch_mm']) == .025
             and float(r['L3_L4_um']) == 17.5]
# 24 V / 150 kHz high-resistance sensitivity from Review-baseline.md.
# Remove the old phase copper contribution, then use actual filled geometry.
with (root/'Thermal.csv').open('w', newline='') as fp:
    out = csv.writer(fp, lineterminator='\n')
    out.writerow('variant A_phase_RMS phase_copper_W subtotal_W max_K_W_for_30K assumed_K_W assumed_tau_s step_s rise_K'.split())
    for v, quadratic, old_r, fixed in [('026', .01880, .00398671, .297),
                                       ('044', .03052, .00412515, .177)]:
        resistances = [float(r['copper_mohm'])/1000 for r in paths if r['variant']==v]
        assert len(resistances)==3 and min(resistances)>0
        for amps in [5, 10, 12, 15]:
            cu = sum(resistances)*amps**2
            watts = (quadratic-old_r)*amps**2 + cu + .0336*amps + fixed
            for theta in [3, 5, 8]:
                for tau in [5, 30, 120]:
                    for t in [1, 10, 60, 300, math.inf]:
                        rise = watts*theta*(-math.expm1(-t/tau))
                        out.writerow([v, amps, round(cu,4), round(watts,4),
                                      round(30/watts,3), theta, tau, t, round(rise,3)])
