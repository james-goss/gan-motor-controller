"""Mechanical and timing screen only. Requires Shapely 2 and KiCad footprint library."""
import csv, json, os, re
from pathlib import Path
from shapely.geometry import Polygon, LineString
from shapely.affinity import rotate, translate
from shapely.ops import polygonize

here = Path(__file__).resolve().parent
root = here.parent/'044'
lib = Path(os.environ.get('KICAD10_FOOTPRINT_DIR','/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints'))
a = json.loads((root/'courtyards.json').read_text())

def courtyard(f):
    lines = re.findall(r'\(fp_line\s*\(start ([^)]+)\)\s*\(end ([^)]+)\)[^"]+"F.CrtYd"',f.read_text())
    shape, = polygonize([LineString([tuple(map(float,p.split())) for p in pair]) for pair in lines])
    return shape

amp = courtyard(lib/'Package_SO.pretty/TSSOP-8_4.4x3mm_P0.65mm.kicad_mod')
adc = courtyard(root/'Package_TO_SOT_SMD.pretty/SOT-23-6.kicad_mod')
candidate = {}
for r,dx,dy in [('U103',.35,-.60),('U203',-.35,-.60),('U5',0,-.45)]:
    x,y = a[r]['loc']
    candidate[r]=(True,x+dx,y+dy,a[r]['rot'],amp)
candidate['ADC_U']=(False,0,-1.7,0,adc)
candidate['ADC_W']=(False,0,1.9,180,adc)
cap = Polygon(a['C76']['pts'][0])
candidate['Extra 1uF']=(False,3.58,1.0,0,rotate(translate(cap,-cap.centroid.x,-cap.centroid.y),90))
existing = {r:(v['back'],Polygon(t)) for r,v in a.items() if r not in candidate and r!='U20' for t in v['pts']}
for r,(back,x,y,deg,shape) in candidate.items():
    existing[r]=(back,translate(rotate(shape,-deg,origin=(0,0)),x,y))
with (here/'Placement-study.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['Item','Face','X mm','Y mm','Top view degrees','Nearest','Courtyard gap mm'])
    for r,(back,x,y,deg,_) in candidate.items():
        gap,near=min((existing[r][1].distance(p),k) for k,(b,p) in existing.items() if k!=r and b==back)
        w.writerow([r,'B' if back else 'F',round(x,6),round(y,6),deg,near,round(gap,4)])
        assert gap>=.1,(r,near,gap)
with (here/'Timing.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['PWM kHz','Half period us','16 clocks at 12.5 MHz us','Typical full step to 0.5 pct us','Half period minus full step us'])
    for k in [50,75,80,100,125,200]:
        w.writerow([k,round(500/k,4),16/12.5,9.6,round(500/k-9.6,4)])
