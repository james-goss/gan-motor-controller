"""Parametric rear module mock-up. CadQuery 2.8, mm. XY is top view with Y up,
Z=0 is PCB underside. See README before considering detailed mechanical design."""
import cadquery as c, math
from pathlib import Path
out=Path(__file__).resolve().parent
capR,bore,wallZ=30.0,27.9,4.7
motorR=30.0 # Example stator radius, not a vendor model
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
# The split follows the USB centreline so the two shells lift off the connectors.
split=3.325
lid=disk(capR,split,7.8-split).edges('>Z').fillet(.3)
# Lower the field of the cover. Keep headroom over the three port mouths.
def sector(start,z,h):
 return block(40,80,h,*xy(26.625,start+20),z,26.625)
hood=sector(11.0,3,6)
for a in angles:
 hood=hood.cut(disk(3.25,2,8).translate((*xy(a,24.65),0)))
lid=lid.cut(disk(32,6.1,2.5).cut(hood))
pocket=disk(bore-.02,2.8,3.6).intersect(sector(12.0,2.5,4))
for a in angles:
 pocket=pocket.cut(disk(4.15,2.3,5).translate((*xy(a,24.65),0)))
lid=lid.cut(disk(bore,3,wallZ-3)).cut(pocket)
rim=disk(capR,-3.85,split+3.85,bore).union(disk(bore+.15,-3.85,.9,5.6))
def port(angle,width,height,z,rad,start=23):
 cutter=c.Workplane('XY').box(31-start,width,height).edges('|X').fillet(rad)
 return cutter.translate(((31+start)/2,0,z)).rotate((0,0,0),(0,0,1),angle)
# Contact window, plug shoulder relief and power connector opening.
windows=[port(53.25,9.64,3.86,split,1.83),port(53.25,12.4,5.9,split,2.7,28.54),
         port(27.25,8.60,5.55,4.02,.38,18.9),port(0,10.90,6.10,4.095,.62,24.3)]
for t in windows:
 lid=lid.cut(t);rim=rim.cut(t)
 assert lid.intersect(t).val().Volume()<1e-6 and rim.intersect(t).val().Volume()<1e-6
lid=lid.cut(block(13.5,14.15,2.65,21.0,0,4.49).intersect(sector(13,4,4)))
base=c.Assembly(name='base')
cover=c.Assembly(name='cover')
motor=c.Assembly(name='motor')
tim=c.Assembly(name='pads')
# Shared M2 axes. The spacers set the stack independently of pad compression.
flange=disk(motorR,-5.85,2.0,19.6)
for i,a in enumerate(angles):
 x,y=xy(a,24.65)
 lid=lid.cut(disk(1.16,4.4,4).translate((x,y,0))).cut(disk(2.11,5.13,2).translate((x,y,0)))
 head=disk(1.94,5.13,.91).cut(c.Workplane('XY').polygon(6,1.72).extrude(1).translate((0,0,5.45)))
 add(cover,head.translate((x,y,0)),f'Flush screw {i+1}',dark)
 add(cover,disk(1.88,1.6,3.1,1.16).translate((x,y,0)),f'Insulating spacer {i+1}',grey)
 rim=rim.union(disk(1.95,-2.95,2.95).translate((x,y,0))).cut(disk(1.16,-4.6,5).translate((x,y,0)))
 flange=flange.cut(disk(.8,-6,3.2).translate((x,y,0)))
for i,a in enumerate([-138,-90,-42]):
 x,y=xy(a,13.6)
 lid=lid.union(block(4.2,5.6,1.85,x,y,2.9,a+90))
 add(tim,block(4.2,5.6,.50,x,y,2.4,a+90),f'Insulating gap pad {i+1}',(.21,.79,.68))
 x,y=xy(a,14.8)
 rim=rim.union(block(4.8,5.6,2.35,x,y,-2.95,a+90))
 add(base,block(4.8,5.6,.56,x,y,-.6,a+90),f'Underside dielectric pad {i+1}',(.21,.79,.68))
 x,y=xy([-120,-90,-60][i],22.35)
 flange=flange.cut(disk(2.35,-6,3.1).translate((x,y,0)))
 rim=rim.cut(disk(2.35,-6,4).translate((x,y,0)))
# Cut flutes into lid, avoiding LED window row. Remaining web 1.1 mm.
for i in range(-5,6):
 y=3.55*i
 w=2*math.sqrt(26**2-y*y)
 left=-w/2 if i<1 or i>3 else -15
 right=min(w/2,13) if abs(y)<9 else w/2
 cut=c.Workplane('XY',origin=((left+right)/2,y,5.8)).slot2D(right-left,1.85).extrude(1)
 for a in angles:cut=cut.cut(disk(2.9,5.5,2).translate((*xy(a,24.65),0)))
 lid=lid.cut(cut.cut(sector(10.1,5,3)))
for i,col in enumerate([(.97,.55,.05),(.21,.86,.39),(.21,.86,.39),(.07,.48,1),(.91,.09,.08)]):
 x,y=-17.98,11.53-1.32*i
 lid=lid.cut(disk(.52,4.5,3).translate((x,y,0)))
 add(cover,disk(.48,2.35,3.74).translate((x,y,0)),f'Light pipe {i+1}',col)
assert lid.intersect(rim).val().Volume()<1e-6
assert len(lid.solids().vals())==len(rim.solids().vals())==1
assert rim.intersect(flange).val().Volume()<1e-6
add(cover,lid,'Fluted lid and three contact bosses',blue)
add(base,rim,'Carrier with magnet aperture',dark)
flange=flange.cut(disk(30.1,-4.7,.23,29.75))
add(motor,disk(30.0,-4.7,.23,29.75),'Flush accent',gold)
add(motor,flange,'Internal mounting ring',blue)
stator=disk(motorR,-21.85,16,22.4).edges('<Z').fillet(.22)
for n in range(7):stator=stator.cut(disk(motorR+.1,-19.85+2*n,.12,motorR-.05))
add(motor,stator,'Lamination envelope',dark)
for n in range(12):
 a=30*n
 add(motor,block(4.3,6.6,15.5,*xy(a,20),-21.55,a).edges('|Z').fillet(.9),f'Winding {n:02}',copper)
for n in range(7):add(motor,disk(motorR,-19.85+2*n,.12,motorR-.05),f'Stator band {n}',grey)
add(motor,disk(15.8,-21.55,15.6,4.05),'Rotor envelope',grey)
add(motor,disk(4,-23.85,19.45),'Shaft',al)
add(motor,disk(3,-4.4,2),'Magnet',gold)
for part in [lid,rim,flange,stator]:
 assert part.cut(disk(30.0001,-30,50)).val().Volume()<1e-6
c.exporters.export(flange,str(out/'Mount-ring.step'))
for n,a in [('Carrier',base),('Lid',cover),('Motor',motor),('Interface',tim)]:save(n,a)
assembly.export(str(out/'Rear-module.step'))
c.exporters.export(lid,str(out/'Lid.step'))
c.exporters.export(rim,str(out/'Carrier.step'))
print('Valid solids, lid volume mm3',lid.val().Volume(),'base',rim.val().Volume())
