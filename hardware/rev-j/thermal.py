"""Run after phase_loss.py. Sensitivity cases only, no measured thermal constants."""
from pathlib import Path
import csv
import math

root = Path(__file__).resolve().parent
with (root/'Phase-loss.csv').open() as fp:
    paths = [r for r in csv.DictReader(fp) if float(r['pitch_mm']) == .025
             and float(r['L3_L4_um']) == (35 if r['variant']=='044' else 17.5)]
from sweep import loss

# Upper room-temperature Rds values with typical hot multipliers.
# Independent current scenarios. DC shunt and contact heat are separate.
with (root/'Thermal.csv').open('w', newline='') as fp:
    out = csv.writer(fp, lineterminator='\n')
    out.writerow('variant bus_V carrier_kHz A_phase_RMS phase_copper_W subtotal_W max_K_W_for_30K assumed_K_W assumed_tau_s step_s rise_K'.split())
    for v, r_hot in [('026', .0035*1.22), ('044', .00585*1.39)]:
        resistances = [float(r['copper_mohm'])/1000 for r in paths if r['variant']==v]
        assert len(resistances)==3 and min(resistances)>0
        for bus in (36,42):
            for amps in [5, 10, 12, 15]:
                cu = sum(resistances)*amps**2
                switching = loss(v=='026',amps,125000,bus)[1:].sum()
                watts = (3*r_hot + .002)*amps**2 + cu + switching
                for theta in [3, 5, 8]:
                    for tau in [5, 30, 120]:
                        for t in [1, 10, 60, 300, math.inf]:
                            rise = watts*theta*(-math.expm1(-t/tau))
                            out.writerow([v, bus, 125, amps, round(cu,4), round(watts,4),
                                          round(30/watts,3), theta, tau, t, round(rise,3)])
