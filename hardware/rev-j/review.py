"""python3 review.py < review.json. Projected copper screen, no board changes."""
import csv,json,sys
import shapely as s
from phase_loss import solve,union
from collections import defaultdict
from pathlib import Path

def rings(q):
    return [[list(g.exterior.coords)]+[list(h.coords) for h in g.interiors]
            for g in s.get_parts(q) if g.geom_type=='Polygon']

def merge(seq):
    return s.union_all(list(seq))

def analyse(v,paths,items):
    zones=json.loads((Path(__file__).parent / v / "zones.json").read_text())
    reserve=merge(s.Polygon(z["pts"]) for z in zones if z["name"].startswith("THERMAL"))
    shapes=[(k,l,n,union(r))for k,l,n,r in items if r]
    window=merge(q for k,l,n,q in shapes if k=='window')
    core=merge(q for k,l,n,q in shapes if k=='zone' and l==3 and n in {a['net'] for ps in paths.values()for a in ps})
    print(v,'window, L4 switching, in window',window.area,core.area,window.intersection(core).area,flush=True)
    for ground,side in [(1,0),(4,5)]:
        plane=merge(q for k,l,n,q in shapes if l==ground and k=='zone' and n=='GND')
        tracks=[(n,q)for k,l,n,q in shapes if l==ground and k=='track']
        gaps=merge(q for n,q in tracks).buffer(.20)
        print('plane',ground+1,'area',round(plane.area,1),'regions',len(s.get_parts(plane)),'tracks',len(tracks),flush=True)
        groups=defaultdict(list)
        for k,l,n,q in shapes:
            if k=='track' and l==side and n!='GND':groups[n].append(q)
        for n,g in groups.items():
            area=merge(g)
            report.writerow([v,side+1,n,*[round(i,5) for i in (area.area,area.difference(plane).area,area.intersection(window).area,area.intersection(gaps).area)]])
    for ph,ps in paths.items():
        for j,path in enumerate(ps):
            for x,y,drill,land in path['vias']:
                sites.writerow([v,ph,x,y,int(reserve.distance(s.Point(x,y))<land/2)])
            r,i=solve(path,.05,.035 if v=='044' else .0175)
            study.writerow([v,ph,path['net'],'L1_L3_L4_L6',len(path['vias']),round(r,5),round(i*15,3),round(r*225,3)])
with open('Via-options.csv','w') as candidates,open('Return-screen.csv','w') as f,open('Phase-options.csv','w') as h:
    sites=csv.writer(candidates,lineterminator='\n')
    sites.writerow(['variant','phase','x_mm','y_mm','land_intersects_thermal_reserve'])
    report=csv.writer(f,lineterminator='\n');study=csv.writer(h,lineterminator='\n')
    report.writerow('variant,outer_layer,net,track_mm2,off_plane_mm2,over_window_mm2,over_inner_trace_corridor_mm2'.split(','))
    study.writerow('variant,phase,net,option,vias,mohm,max_via_15A,loss_mW_15A'.split(','))
    for v,parts in json.load(sys.stdin).items():analyse(v,*parts)
