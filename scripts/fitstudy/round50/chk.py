import os; HERE = os.path.dirname(os.path.abspath(__file__))
import json,sys,os
sys.path.insert(0,HERE); from geo import *
pl=json.load(open(sys.argv[1] if len(sys.argv)>1 else ''+HERE+'/pl.json'))
R=22.5
board=Point(0,0).buffer(R,256)
items={'F':[],'B':[]}
for r,(x,y,rot) in pl.items():
    cy,ho=LOCAL[r]; sd=side_of(r)
    wc=place(cy,x,y,rot); wh=place(ho,x,y,rot)
    if wc is not None: items[sd].append((r,wc))
    if wh is not None: items['B' if sd=='F' else 'F'].append((r+'(holes)',wh))
iss=[]
for sd in 'FB':
    L=items[sd]
    for i in range(len(L)):
        for j in range(i+1,len(L)):
            a,b=L[i],L[j]
            if a[0].split('(')[0]==b[0].split('(')[0]: continue
            ar=a[1].intersection(b[1]).area
            if ar>0.005: iss.append('%s %s / %s %.2f'%(sd,a[0],b[0],ar))
print(len(iss)); print('\n'.join(iss))
