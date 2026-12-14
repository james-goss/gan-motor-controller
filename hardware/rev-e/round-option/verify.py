"""Run with Python + Shapely against KiCad courtyard exports in both folders."""
import csv,itertools,math,json
from pathlib import Path
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely.affinity import rotate
root=Path(__file__).resolve().parent
for var in ('026','044'):
    folder=root/var
    rows={r['Reference']:r for r in csv.DictReader((folder/'Placement.csv').open())}
    d=json.loads((folder/'courtyards.json').read_text())
    assert len(d)==126 and set(rows)==set(d) and not {'R310','U303','C311','R311','C312'}&set(d)
    assert {'R1','R110','R210','U103','U203','RT1','D10','D11','D12','D13','D14'}<=set(d)
    layers={k:r['Face'] for k,r in rows.items()}
    shapes={}
    for k,v in d.items():
        s=unary_union([Polygon(p) for p in v['pts']])
        assert not s.is_empty
        shapes[k]=s
        assert k=='J3' or Point(0,0).buffer(25,128).contains(s),k
        assert math.dist(v['loc'],[float(rows[k][a+' mm']) for a in 'XY'])<.0001
        if k in ('J3','J7'):
            for i,(_,pt,w,h) in enumerate(v['pads']):
                pin=k+'.'+str(i)
                layers[pin]='F' if k=='J7' else 'B'
                shapes[pin]=Point(pt).buffer(max(w,h)/2+.13)
    zones=json.loads((folder/'zones.json').read_text())
    for z in zones:
        layers[z['name']]='B'
        shapes[z['name']]=Polygon(z['pts']) if 'pts' in z else Point(0,0).buffer(4.8,128)
    checks=[]
    for k,j in itertools.combinations(shapes,2):
        if not set(layers[k])&set(layers[j]) or (k.startswith(('J7.','J3.')) and k[:3]==j[:3]):continue
        if j=='ENCODER_KEEPOUT' and k in ('U30','C30','C31'):continue
        checks.append((shapes[k].distance(shapes[j]),k,j))
    assert min(checks)[0]>0,min(checks)
    print(var,'minimum edge gap between checked outlines including hole reserves',min(checks))
    for n,ang in enumerate([-48,0,48],1):
        top=rotate(box(-2.1,10.8,2.1,16.4),-ang,origin=(0,0))
        low=rotate(box(-2.4,12,2.4,17.6),-ang,origin=(0,0))
        zone=shapes['THERMAL_'+'UVW'[n-1]]
        assert zone.contains(low)
        ref='U'+str(n)+'01'
        assert shapes[ref].contains(top)
        assert rows[ref]['Value'].endswith(var)
        print(ref,'back reserve',round(zone.area,2),'mm2, boss border',round(low.distance(zone.boundary),3),'mm')
    for j,ang in enumerate([-30,0,30],1):
        a=math.radians(ang)
        pt=Point(22.35*math.sin(a),22.35*math.cos(a))
        assert pt.distance(Point(d['J'+str(j)+'01']['loc']))<.001
    print('adjacent package centre spacing',round(math.dist(d['U101']['loc'],d['U201']['loc']),3),'mm')
