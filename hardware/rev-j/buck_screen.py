"""LM5017 first-order CCM sensitivity. See Buck.md for assumptions and limits."""
from pathlib import Path
import csv

ron = 75e3
with Path(__file__).with_name("Buck-screen.csv").open("w") as file:
    out = csv.writer(file, lineterminator="\n")
    out.writerow("Vin_V case Ton_ns fb_mVpp mid_V dI_App Iout_at_700mA_peak_A peak_at_400mA_A peak_at_500mA_A".split())
    for vin in (30, 36, 42, 54, 69.4):
        # Scale the 48 V, 100 kOhm table endpoints as sensitivities only.
        for case, factor, inductance in (("nom", 1, 22), ("short", 188/208.333, 22),
                                         ("long_low_L", 336/208.333, 17.6), ("long_bias", 336/208.333, 15.84)):
            ton = 1e-10 * ron / vin * factor
            ripple = (vin-5) * ton / (43e3 * 3.3e-9)
            di = (vin-5) * ton / (inductance * 1e-6)
            out.writerow([vin, case, round(ton*1e9, 1), round(ripple*1000, 2),
                          round((1.225 + ripple/2)*4.01, 4),
                          *(round(a, 4) for a in (di, .7-di/2, .4+di/2, .5+di/2))])

# Explicit simultaneous load allocations, not measured device consumption.
with Path(__file__).with_name("Rail-budget.csv").open("w") as file:
    out = csv.writer(file, lineterminator="\n")
    out.writerow("case direct_5V_mA V33_incl_AUX18_mA CORE_mA efficiency assumed_feed_V GATE5_total_mA margin_to_300mA".split())
    for name, direct, logic, core in [('bringup', 60, 100, 100),
                                       ('pilot', 100, 160, 220),
                                       ('stress', 135, 240, 450)]:
        amps = direct + (3.3*logic + core)/(4.8*.80)
        out.writerow([name, direct, logic, core, .80, 4.8, round(amps,1), round(300-amps,1)])
