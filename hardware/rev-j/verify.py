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
    assert len(d)==(236 if var=='026' else 229) and all('TP'+str(i) in d for i in range(1,15)) and set(rows)==set(d) and not {'R310','U303','C311','R311','C312'}&set(d)
    assert {'R1','R110','R210','U103','U203','RT1','D10','D11','D12','D13','D14'}<=set(d)
    layers={k:r['Face'] for k,r in rows.items()}
    shapes={}
    board=Point(0,0).buffer(27.5,256).difference(box(26.8,-4,28,4))
    assert len(d['J1']['pads'])==4
    for num,pt,w,h in d['J1']['pads']:
        assert board.contains(Point(pt).buffer(max(w,h)/2+.25))
    for k,v in d.items():
        s=unary_union([Polygon(p) for p in v['pts']])
        assert not s.is_empty
        shapes[k]=s
        assert k in ('J3','J1','J4') or board.contains(s),k
        assert math.dist(v['loc'],[float(rows[k][a+' mm']) for a in 'XY'])<.0001
        if k in ('J3','J7','J1','J4'):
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
        if not set(layers[k])&set(layers[j]) or (k.startswith(('J7.','J3.','J4.')) and k[:3]==j[:3]):continue
        if j=='ENCODER_KEEPOUT' and k in ('U30','C30','C31'):continue
        checks.append((shapes[k].distance(shapes[j]),k,j))
    assert min(checks)[0]>0,min(checks)
    print(var,'minimum edge gap between checked outlines including hole reserves',min(checks))
    for n,ang in enumerate([-48,0,48],1):
        top=rotate(box(-2.1,12.1,2.1,17.7),-ang,origin=(0,0))
        low=rotate(box(-2.4,13.3,2.4,17.6 if ang else 18.9),-ang,origin=(0,0))
        zone=shapes['THERMAL_'+'UVW'[n-1]]
        assert zone.contains(low)
        ref='U'+str(n)+'01'
        assert shapes[ref].contains(top)
        assert rows[ref]['Value'].endswith(var)
        print(ref,'back reserve',round(zone.area,2),'mm2, boss border',round(low.distance(zone.boundary),3),'mm')
    for j,ang in enumerate([-30,0,30],1):
        a=math.radians(ang)
        pt=Point(23.65*math.sin(a),23.65*math.cos(a))
        assert pt.distance(Point(d['J'+str(j)+'01']['loc']))<.001
    print('adjacent package centre spacing',round(math.dist(d['U101']['loc'],d['U201']['loc']),3),'mm')

    # Reflection symmetry for the two sensed phases, reflected amplifier centres.
    for k, a in [('R110', 300), ('R210', 240)]:
        assert abs(d[k]['rot'] - a) < .001
        assert math.dist(d[k]["loc"], (-14.7 if k=="R110" else 14.7,15.35)) < .001
    for left, right in [('R110','R210'), ('U103','U203'), ('C111','C211')]:
        x,y = d[left]['loc']
        assert math.dist((-x,y), d[right]['loc']) < .001
    for k, a in [('J1',0), ('J4',117.25), ('J3',143.25)]:
        assert abs(d[k]['rot'] - a) < .001
    for a,b in [('J1','J4'),('J4','J3'),('J3','U10')]:
        print(a,b,'courtyard gap', round(shapes[a].distance(shapes[b]),3),'mm')
    print('Matched shunts at x = ±14.70 mm, y = 15.35 mm, mirrored amplifier and bypass centres')

    # The rounded relief between USB anchors is contained inside this conservative box.
    relief=rotate(box(25.75,-2.8,28,2.8),-53.25,origin=(0,0))
    for k in d:
        if k!='J3':assert not shapes[k].intersects(relief),k
    for k,radius in [('H1',1.95),('H2',1.95),('H3',1.95)]:
        centre=Point(d[k]['loc'])
        assert abs(centre.distance(Point(0,0))-24.65)<.001
        for j in d:
            if j!=k:assert shapes[j].distance(centre)>radius,(k,j)
    print('M2 supports clear, USB centre relief clear of adjacent courtyards')
