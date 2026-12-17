"""Positive feed and return spreading resistance for a grouped DC load."""
import csv
import sys
import json
from phase_loss import solve

data = json.load(sys.stdin)
out = csv.writer(sys.stdout,lineterminator='\n')
out.writerow('variant mesh_mm VIN_mohm BUS_mohm GND_mohm shunt_mohm total_mohm drop_mV_at_15A watts_at_15A'.split())
for v, paths in data.items():
    for pitch in (.15,.10,.075):
        r = [solve(paths[k],pitch,.035 if v=='044' else .0175,(0,.10,.55,1.05,1.50,1.60))[0]
             for k in ('VIN','BUS','GND')]
        total = 1 + sum(r)
        out.writerow([v,pitch,*[round(x,5) for x in (*r,1,total,15*total,.225*total)]])
        sys.stdout.flush()
