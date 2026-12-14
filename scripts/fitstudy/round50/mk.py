import os; HERE = os.path.dirname(os.path.abspath(__file__))
import json,os
exec(open(''+HERE+'/layout50.py').read())
if os.path.exists(''+HERE+'/misc50.py'): exec(open(''+HERE+'/misc50.py').read())
base=json.load(open(''+HERE+'/pl.json'))
for r in base:
    if r not in PL: PL[r]=base[r]
json.dump(PL,open(''+HERE+'/plL.json','w'))
import sys; sys.path.insert(0,HERE)
from geo import LOCAL, place
from shapely.ops import unary_union
zs=[]
for k,name in ((1,'U'),(2,'V'),(3,'W')):
    n=k*100; refs=['U%d'%(n+1),'C%d'%(n+9),'C%d'%(n+10),'C%d'%(n+4),'C%d'%(n+6)]
    hull=unary_union([place(LOCAL[r][0],*PL[r]) for r in refs]).convex_hull.buffer(0.5,join_style=2).simplify(0.05)
    zs.append(dict(name='THERMAL_'+name,layer='B.Cu',kind='copper',pts=[[round(x,3),round(y,3)] for x,y in list(hull.exterior.coords)[:-1]]))
zs.append(dict(name='ENCODER_KEEPOUT',layer='B',kind='keepout_footprints',circle=[0,0,4.8],except_refs=['U30','C30','C31']))
json.dump(zs,open(''+HERE+'/zones50.json','w'),indent=1)
