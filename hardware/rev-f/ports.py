"""Check nominal connector vertices in the embedded KiCad models. Run with NumPy."""
import numpy as np,json,struct,sys
from pathlib import Path
import base64,re
html=Path(__file__).with_name("Viewer.html").read_text()
for var in ["026","044"]:
 print("R"+var)
 q=base64.b64decode(re.search('id="data'+var+'"[^>]*>([^<]+)',html)[1]);g=json.loads(q[20:20+struct.unpack_from('<I',q,12)[0]])
 def rec(idx,M,group=''):
  n=g['nodes'][idx];W=np.eye(4)
  if 'matrix' in n:W=np.array(n['matrix']).reshape(4,4).T
  else:
   x,y,z,w=n.get('rotation',[0,0,0,1]);W[:3,:3]=np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]])@np.diag(n.get('scale',[1]*3));W[:3,3]=n.get('translation',[0,0,0])
  M=M@W
  if n.get('name') in ['J3','U101','U30','J4','D10','J1','C3','L40','U10']:group=n['name']
  if 'mesh' in n:
   for p in g['meshes'][n['mesh']]['primitives']:
    a=g['accessors'][p['attributes']['POSITION']]
    bv=g['bufferViews'][a['bufferView']]
    arr=np.ndarray((a['count'],3),dtype='<f4',buffer=q,offset=28+struct.unpack_from('<I',q,12)[0]+bv.get('byteOffset',0)+a.get('byteOffset',0),strides=(bv.get('byteStride',12),4))
    r.setdefault(group,[]).append(1000*(arr@M[:3,:3].T+M[:3,3]))
  for k in n.get('children',[]):rec(k,M,group)
 r={}
 for k in g['scenes'][0]['nodes']:rec(k,np.eye(4))
 for k,ang in [('J3',53.25),('J4',27.25),('J1',0)]:
  x,z,y=np.concatenate(r[k]).T;t=np.deg2rad(ang);v=np.array([x*np.cos(t)-y*np.sin(t),x*np.sin(t)+y*np.cos(t),z]).T
  front,edge,width,height,mid,corner=dict(J3=(28.225,25.75,9.64,3.86,3.325,1.83),J1=(28.38,26.8,10.90,6.1,4.095,.62),J4=(29.65,27.5,8.60,5.55,4.02,.38))[k]
  assert abs(v[:,0].max()-front)<.002
  assert np.max(np.hypot(v[:,0],v[:,1]))<=30.0
  w=v[np.hypot(v[:,0],v[:,1])>27.899]
  # Signed distance from the projected vertices to the rounded port.
  a=np.abs(w[:,1:]-[0,mid])-[width/2-corner,height/2-corner]
  gap=corner-np.linalg.norm(np.maximum(a,0),axis=1)-np.minimum(np.max(a,axis=1),0)
  print(k,'face',front,'overhang',round(front-edge,3),'minimum nominal aperture gap',round(gap.min(),3))
  assert gap.min()>.15
 # Optional regression check for blocked openings in the actual STEP export.
 if '--solids' in sys.argv:
  import cadquery as cq
  from OCP.BRepClass3d import BRepClass3d_SolidClassifier
  from OCP.gp import gp_Pnt
  from OCP.TopAbs import TopAbs_IN
  for part in ('Carrier','Lid'):
   path=Path(__file__).parent/'enclosure'/(part+'.step')
   solid=cq.importers.importStep(str(path)).solids()
   assert solid.size()==1 and solid.val().isValid()
   classifier=BRepClass3d_SolidClassifier(solid.val().wrapped)
   for ref in ('J1','J3','J4','C3','L40','U10','U101','U30'):
    # KiCad GLB Y is height. STEP Y points up in the board plan.
    for x,z,y in np.unique(np.concatenate(r[ref]).round(4),axis=0):
     if (part=='Lid') != (z>3.325):
      continue
     classifier.Perform(gp_Pnt(x,-y,z),.001)
     assert classifier.State()!=TopAbs_IN,(var,part,ref,x,-y,z)
   print(part,'selected mesh vertices clear of STEP material')
