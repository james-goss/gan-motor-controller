"""Plot the layer 5 fill and candidate L6 crossings from export_review.py."""
import json,sys
import shapely as s
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch,Circle
from matplotlib.path import Path
from phase_loss import union

fig,axes=plt.subplots(1,2,figsize=(12,6.85))
fig.set_facecolor('#f4f7f7')
for ax,(v,(_,items)) in zip(axes,json.load(sys.stdin).items()):
    data=[(k,l,n,union(r))for k,l,n,r in items if r and l in (1,4,5,-1)]
    def plot(geom,c):
        for p in s.get_parts(geom):
            if p.geom_type!='Polygon' or p.is_empty:continue
            p=s.orient_polygons(p)
            ax.add_patch(PathPatch(Path.make_compound_path(*[Path(r.coords) for r in [p.exterior,*p.interiors]]),fc=c,lw=0))
    ax.add_patch(Circle((0,0),27.5,fc='#e2eaeb'))
    ground=s.union_all([q for k,l,n,q in data if k=='zone' and l==4 and n=='GND'])
    for p in s.get_parts(ground):
        print(v,round(p.area,2),'mm2 ground, ground vias touching',sum(1 for k,l,n,q in data if k=='via' and n=='GND' and q.intersects(p)))
    plot(ground,'#164558')
    plot(s.union_all([q for k,l,n,q in data if k=='window']),'#b3d8d2')
    traces=[(n,q)for k,l,n,q in data if k=='track' and l==4]
    for n,q in traces:plot(q,'#f89a31')
    for k,l,n,q in data:
        if k!='track' or l!=5 or n in ['V33','GND','BUS','SYS5','GATE5','AUX18','CORE']:continue
        for m,t in traces:
            if n!=m and q.intersects(t):
                x,y=q.intersection(t).centroid.coords[0]
                print(v,n,m,round(x,2),round(y,2))
                ax.add_patch(Circle((x,y),.46,fc='none',ec='#ef4760',lw=1.5))
    ax.set(xlim=(-28,28),ylim=(28,-28),aspect='equal')
    ax.axis('off')
    ax.set_title('R'+v+'   /   '+str(len(set(n for n,q in traces)))+' nets routed on L5',loc='left',fontsize=13,color='#163644')
fig.subplots_adjust(left=.03,right=.97,top=.86,bottom=.09,wspace=.06)
fig.text(.03,.937,'Ground return review    /    L5 viewed from the front',fontsize=18,weight='bold',color='#163644')
for x,c,t in [(.03,'#164558','Ground fill'),(.215,'#82bdb3','Phase windows'),(.425,'#e88822','L5 tracks'),(.595,'#ef4760','Overlap with L6 signal copper')]:
    fig.text(x,.043,'●',color=c,fontsize=14)
    fig.text(x+.022,.043,t,color='#163644',fontsize=11)
fig.savefig('renders/returns.png',dpi=190)
