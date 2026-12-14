"""Parametric rear module mock-up. CadQuery 2.8, mm. XY is top view with Y up,
Z=0 is PCB underside. See README before considering detailed mechanical design."""
import cadquery as c, math
from pathlib import Path
out=Path(__file__).resolve().parent
capR,bore,wallZ=28,25.7,6.4
motorR=30 # Example stator radius, not a vendor model
def disk(r,z,h,b=0):
 p=c.Workplane('XY',origin=(0,0,z)).circle(r)
 if b:p=p.circle(b)
 return p.extrude(h)
def block(w,d,h,x,y,z,a=0):
 return c.Workplane('XY').box(w,d,h,centered=(True,True,False)).rotate((0,0,0),(0,0,1),a).translate((x,y,z))
def xy(a,r):
 return r*math.cos(math.radians(a)),r*math.sin(math.radians(a))
def finish(o,t=.3):
 return o.edges('%Circle').fillet(t)
dark=(.122,.16,.19);blue=(.24,.335,.395);grey=(.43,.53,.59);al=(.64,.71,.75);copper=(.84,.415,.16);gold=(.96,.64,.18)
assembly=c.Assembly(name='Rear module')
def save(name,a):
 a.export(str(out/(name+'.glb')),tolerance=.035,angularTolerance=.12)
 assembly.add(a,name=name)
def add(a,o,n,col):
 assert o.val().isValid(),n
 a.add(o,name=n,color=c.Color(*col))
# Through fasteners, notional clearance bores. No taps, threads or screw preload model.
angles=[90,210,330]
lid=finish(disk(capR,wallZ,1.4),.24)
rim=finish(disk(capR,-4.2,10.6,bore),.25).union(disk(bore+.15,-4.2,.9,5.6))
base=c.Assembly(name='base')
cover=c.Assembly(name='cover')
motor=c.Assembly(name='motor')
tim=c.Assembly(name='pads')
for i,a in enumerate(angles):
 x,y=xy(a,28.8)
 lid=lid.union(disk(3.1,6.4,1.4).translate((x,y,0)))
 rim=rim.union(disk(3.1,-4.2,10.6).translate((x,y,0)))
 lid=lid.cut(disk(1.45,6,4).translate((x,y,0))).cut(disk(2.53,6.72,2).translate((x,y,0)))
 rim=rim.cut(disk(1.45,-6,14).translate((x,y,0)))
 head=disk(2.28,6.75,.97).cut(c.Workplane('XY').polygon(6,2.36).extrude(1).translate((0,0,7.14)))
 add(cover,head.translate((x,y,0)),f'Cap screw {i+1}',dark)
 x,y=xy(a,22.15)
 rim=rim.union(disk(2.12,-3.3,3.3).translate((x,y,0))).cut(disk(.82,-4.6,5).translate((x,y,0)))
# Slots run to the parting line. Feed the harness before fitting lid.
for a,width,low in [(0,14.8,.55),(180,10.4,.5),(44,13.2,-.35)]:
 rim=rim.cut(block(13,width,11,*xy(a,29),low,a))
for i,a in enumerate([-138,-90,-42]):
 x,y=xy(a,13.6)
 lid=lid.union(block(4.2,5.6,3.55,x,y,2.9,a+90))
 add(tim,block(4.2,5.6,.50,x,y,2.4,a+90),f'Insulating gap pad {i+1}',(.21,.79,.68))
 x,y=xy(a,14.8)
 rim=rim.union(block(4.8,5.6,2.7,x,y,-3.3,a+90))
 add(base,block(4.8,5.6,.56,x,y,-.6,a+90),f'Underside dielectric pad {i+1}',(.21,.79,.68))
 x,y=xy([-120,-90,-60][i],22.35)
 rim=rim.cut(disk(2.35,-6,4).translate((x,y,0)))
# Cut flutes into lid, avoiding LED window row. Remaining web 1.1 mm.
for i in range(-5,6):
 y=3.55*i
 w=2*math.sqrt(24**2-y*y)
 left=-w/2 if i<1 or i>3 else -15
 right=min(w/2,12) if abs(y)<9 else w/2
 cut=c.Workplane('XY',origin=((left+right)/2,y,7.5)).slot2D(right-left,1.85).extrude(1)
 lid=lid.cut(cut)
for i,col in enumerate([(.97,.55,.05),(.21,.86,.39),(.21,.86,.39),(.07,.48,1),(.91,.09,.08)]):
 x,y=-17.98,11.53-1.32*i
 lid=lid.cut(disk(.52,6.2,3).translate((x,y,0)))
 add(cover,disk(.48,2.35,5.44).translate((x,y,0)),f'Light pipe {i+1}',col)
# Local flats align with port faces. Clearance pockets below the 7.8 mm skin.
lid=lid.cut(block(20,15.2,1.1,23.6,0,6.0)).cut(block(11,10.6,.9,-24,0,6))
for a,r,w in [(0,24.4,16),(44,25.38,13.6),(180,28,10.5)]:
 tool=block(10,w,12,*xy(a,r+5),-.45,a)
 lid=lid.cut(tool)
 rim=rim.cut(tool)
add(cover,lid,'Finned lid and three contact bosses',blue)
add(base,rim,'Carrier with magnet aperture',dark)
add(base,disk(28.02,5.84,.29,27.87).cut(block(16,16.8,2,29,0,5)).cut(block(16,11,2,-29,0,5)).cut(block(16,15,2,*xy(44,29),5,44)),'Parting line accent',gold)
# Illustrative actuator support. The flange must be adapted to the actual motor.
flange=disk(32,-7,2.8,25)
for a in angles:flange=flange.cut(disk(1.05,-7.2,3.2).translate((*xy(a,28.8),0)))
add(motor,flange,'Example rear flange',grey)
add(motor,finish(disk(motorR,-23,16,22.4),.22),'Lamination envelope',dark)
for n in range(12):
 a=30*n
 add(motor,block(4.3,6.6,15.5,*xy(a,20),-22.7,a).edges('|Z').fillet(.9),f'Winding {n:02}',copper)
for n in range(7):add(motor,disk(motorR+.03,-21+2*n,.12,motorR-.05),f'Stator band {n}',grey)
add(motor,disk(15.8,-22.7,15.6,4.05),'Rotor envelope',grey)
add(motor,disk(4,-25,20.6),'Shaft',al)
add(motor,disk(3,-4.4,2),'Magnet',gold)
for n,a in [('Carrier',base),('Lid',cover),('Motor',motor),('Interface',tim)]:save(n,a)
assembly.export(str(out/'Rear-module.step'))
c.exporters.export(lid,str(out/'Lid.step'))
c.exporters.export(rim,str(out/'Carrier.step'))
print('Valid solids, lid volume mm3',lid.val().Volume(),'base',rim.val().Volume())
