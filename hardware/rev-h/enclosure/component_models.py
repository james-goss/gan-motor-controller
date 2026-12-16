import cadquery as cq
from pathlib import Path as P
import shutil
out=P(__file__).resolve().parent.parent/'026/models'
def add(x,y,z,w,d,h,col,r=0,rot=0):
 b=cq.Workplane('XY').box(w,d,h)
 if r:b=b.edges().fillet(r)
 a.add(b.rotate((0,0,0),(0,0,1),rot).translate((x,y,z+h/2)),color=cq.Color(*col))
def save(n):
 f=out/(n+'.step')
 a.save(str(f))
 shutil.copyfile(f,P(__file__).resolve().parent.parent/'044/models'/f.name)
metal=(.74,.77,.81);metal2=(.54,.56,.6);dark=(.12,.14,.16);gold=(.89,.69,.28)
a=cq.Assembly()
add(0,0,.012,4.5,7,.756,dark,.055)
for s in [-1,1]:
 add(s*1.149,-1.087,.766,1.576,4.282,.034,metal2,.012)
 for j in range(7):add(s*2.205,.163-j*.5,0,.12,.22,.2,metal,.014)
 for j in range(4):add(s*2.205,3.075-j*.5,0,.12,.22,.2,metal,.014)
for j in range(5):add(.825-.5*j,3.46,0,.21,.11,.2,metal,.012)
for j in range(4):add(.825-.5*j,-3.46,0,.21,.11,.2,metal,.012)
a.add(cq.Workplane("XY").circle(.144).extrude(.012).translate((-1.775,3,.766)),color=cq.Color(.85,.87,.89))
save('VBN0018A')
a=cq.Assembly()
add(0,0,0,6.5,1.42,.2,metal2,.06)
add(-3.14,0,0,.22,2.5,2.5,metal,.08)
add(-2.76,0,2.3,.98,2.46,.2,metal,.07)
add(-2.76,0,0,.98,2.46,.2,metal,.07)
add(2.02,0,2.28,2.45,2.16,.22,metal,.08)
add(2.02,0,0,2.45,2.16,.22,metal,.08)
for j in [1,-1]:
 add(2.02,1.14*j,.14,2.45,.22,2.22,metal,.085)
 add(-.5,.65*j,.5,2.96,.19,1.51,metal2,.065,j*21)
 add(1.91,.51*j,2.49,1.55,.09,.01,metal2)
save('AVX025')
for i,c in enumerate([(.97,.55,.05),(.21,.86,.39),(.21,.86,.39),(.07,.48,1),(.95,.06,.07)]):
 a=cq.Assembly()
 add(0,0,0,1,.5,.16,(.93,.92,.86),.024)
 for j in [-1,1]:add(j*.41,0,.01,.2,.515,.2,metal,.022)
 add(0,0,.16,.72,.5,.26,c,.06)
 save('D'+str(i+10))
