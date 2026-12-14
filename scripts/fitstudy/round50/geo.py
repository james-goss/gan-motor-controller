import json, math, sys

from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, polygonize
from shapely import affinity
FPS=json.load(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'fps.json')))
def local_shapes(ref):
    v=FPS[ref]; polys=[]; lines=[]
    for c in v['cy']:
        k=c[0]
        if k=='rect': polys.append(box(min(c[1],c[3]),min(c[2],c[4]),max(c[1],c[3]),max(c[2],c[4])))
        elif k=='poly': polys.append(Polygon(c[1]))
        elif k=='circle': polys.append(Point(c[1],c[2]).buffer(c[3],24))
        elif k=='line': lines.append(LineString([(c[1],c[2]),(c[3],c[4])]))
    if lines: polys += list(polygonize(unary_union(lines)))
    cy=unary_union(polys) if polys else None
    holes=[Point(h[1],h[2]).buffer(max(h[3]/2+0.2,max(h[4],h[5])/2),16) for h in v['holes']]
    return cy, unary_union(holes) if holes else None
def place(shape,x,y,rot):
    # KiCad: world = pos + rot_xy(local) ; rot_xy(x,y)=(x c + y s, -x s + y c)
    if shape is None: return None
    c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot))
    return affinity.affine_transform(shape,[c,s,-s,c,x,y])
LOCAL={r:local_shapes(r) for r in FPS}
def side_of(ref): return 'B' if FPS[ref]['layer']=='B.Cu' else 'F'
# rim power/phase leads: plain 3.0 mm THT pad, 1.5 mm drill (16 AWG), courtyard d3.6
for _r in ('J1','J2','J101','J201','J301'):
    if _r in LOCAL: LOCAL[_r]=(Point(0,0).buffer(1.8,32), Point(0,0).buffer(1.5,32))
# W-phase sense parts (optional, DNP in rev A) reuse phase U's footprints
for _w,_u in (('R310','R110'),('U303','U103'),('C311','C111'),('R311','R111'),('C312','C112')):
    if _w not in FPS:
        FPS[_w]=dict(FPS[_u]); LOCAL[_w]=LOCAL[_u]
