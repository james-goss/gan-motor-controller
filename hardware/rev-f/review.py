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
            n=path['net']
            top,mid,bot=map(union,path['copper'])
            extras={}
            for l in (1,2,4):
                obs=merge(q for k,i,m,q in shapes if m!=n and i in (l,-1) and k!='window' and q.bounds[3]>4)
                extras[l]=rings(mid.intersection(window).difference(obs.buffer(.205)).buffer(-.09).buffer(.09))
            via_sites=[]
            if j==0:
                avoid=merge(q for k,i,m,q in shapes if k!='window' and q.bounds[3]>4 and (k not in ('track','zone') or m!=n))
                available=mid.intersection(top).buffer(-.28).difference(avoid.buffer(.49))
                src=union(path['contacts'][0][0]).centroid
                for _ in range(2):
                    points=[s.Point(x/10,y/10) for x in range(round(src.x*10)-45,round(src.x*10)+46) for y in range(round(src.y*10)-45,round(src.y*10)+46)]
                    pts=[p for p in points if available.contains(p)]
                    if not pts:break
                    p=min(pts,key=src.distance)
                    via_sites.append([p.x,p.y,.3,.55])
                    sites.writerow([v,ph,p.x,p.y,int(reserve.distance(p)<.275)])
                    available=available.difference(p.buffer(.82))
                print(v,ph,'extra candidates',via_sites,flush=True)
            for design,ls,extra in [('base',[0,3,5],False),('vias',[0,3,5],True),('L3',[0,2,3,5],False),('L3_vias',[0,2,3,5],True),('six',[0,1,2,3,4,5],False),('both',[0,1,2,3,4,5],True)]:
                def expand(orig,fill):
                    return [orig[{0:0,3:1,5:2}[l]] if l in (0,3,5) else fill.get(l,[]) for l in ls]
                contacts=[expand(c,{} if j==0 and ph!='V' else {l:c[1]for l in ls}) for c in path['contacts']]
                board=dict(net=n,copper=expand(path['copper'],extras),contacts=contacts,vias=path['vias']+(via_sites if extra else []))
                depths=[(0,.13,.55,1.05,1.47,1.6)[l]for l in ls]
                r,i=solve(board,.05,.0175,depths)
                study.writerow([v,ph,n,design,len(board['vias']),round(r,5),round(i*12,3),round(r*144,3)])
with open('Via-options.csv','w') as candidates,open('Return-screen.csv','w') as f,open('Phase-options.csv','w') as h:
    sites=csv.writer(candidates,lineterminator='\n')
    sites.writerow(['variant','phase','x_mm','y_mm','land_intersects_thermal_reserve'])
    report=csv.writer(f,lineterminator='\n');study=csv.writer(h,lineterminator='\n')
    report.writerow('variant,outer_layer,net,track_mm2,off_plane_mm2,over_window_mm2,over_inner_trace_corridor_mm2'.split(','))
    study.writerow('variant,phase,net,option,vias,mohm,max_via_12A,loss_mW_12A'.split(','))
    for v,parts in json.load(sys.stdin).items():analyse(v,*parts)
