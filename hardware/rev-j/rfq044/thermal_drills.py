"""Cross-check KiCad footprint thermal drills against the actual R044 NC file."""
import csv, json, re, zipfile
from collections import Counter
from pathlib import Path

base = Path(__file__).resolve().parent
parts = json.loads((base.parent/'044/courtyards.json').read_text())
with zipfile.ZipFile(base/'Gerbers-only.zip') as z:
    name, = [n for n in z.namelist() if n.endswith('-PTH.drl')]
    drill = z.read(name).decode()
assert 'METRIC' in drill and 'T2C0.300\n' in drill
hits = Counter(re.findall(r'X([-\d.]+)Y([-\d.]+)', drill.split('\nT2\n')[1].split('\nT')[0]))
rows = []
for ref in ('U101','U201','U301'):
    pads = parts[ref]['pads']
    assert Counter(p[0] for p in pads)=={'6':9,'17':6}
    for pad,(x,y),w,h in pads:
        assert w==h==0.60
        match, = [p for p in hits if abs(float(p[0])-100-x)<.00051 and abs(float(p[1])+100+y)<.00051]
        assert hits.pop(match)==1
        rows.append([ref,pad,*match,.30,w,'Require resin fill and copper cap'])
assert not hits
with (base/'Thermal-drills.csv').open('w') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['Reference','Pad','NC X mm','NC Y mm','Drill mm','Land mm','CAM request'])
    writer.writerows(rows)
print(len(rows),'thermal drills matched')
