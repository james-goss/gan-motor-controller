"""Odd-mode 2D electrostatic screen. Dimensions in mm. No solder mask or nearby copper.
Symmetry and L2 are 0 V, one track is +1 V. Outer boundaries have zero normal flux.
Integrate field energy on a nonuniform grid with and without dielectric to get C and C0.
Zdiff = 2/(c sqrt(C C0)). Capacitances here are divided by vacuum permittivity.
"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
def odd(w,g,h,t,er,step=.005):
 def axis(*edges):
  return np.unique(np.concatenate([np.linspace(a,b,max(2,int(np.ceil((b-a)/step))+1)) for a,b in zip(edges,edges[1:])]+[edges[-1]+np.geomspace(step,2,32)]))
 x=axis(0,g/2,g/2+w); y=axis(0,h,h+t)
 X,Y=np.meshgrid(x,y)
 fixed=(X>=g/2)&(X<=g/2+w)&(Y>=h)&(Y<=h+t)
 free=(X>0)&(Y>0)&~fixed
 q=np.arange(X.size).reshape(X.shape)
 def cap(e):
  eps=np.where(y[:-1]<h,e,1)
  def mid(a):return (np.r_[a,0]+np.r_[0,a])/2
  a,b,z=[np.r_[m.ravel(),n.ravel()] for m,n in [(q[:,:-1],q[:-1]),(q[:,1:],q[1:]),(mid(eps*np.diff(y))[:,None]/np.diff(x),mid(np.diff(x))[None,:]*(eps/np.diff(y))[:,None])]]
  A=coo_matrix((np.r_[z,z,-z,-z],(np.r_[a,b,a,b],np.r_[a,b,b,a]))).tocsr()
  u=fixed.ravel().astype(float);f=q[free]
  u[f]=spsolve(A[f][:,f],-(A@u)[f])
  return u@(A@u)
 return 2*376.73/np.sqrt(cap(1)*cap(er))

if __name__ == '__main__':
    import csv
    from pathlib import Path
    with Path(__file__).with_name('USB-section.csv').open('w',newline='') as stream:
        out=csv.writer(stream,lineterminator='\n')
        out.writerow(['case','width_mm','gap_mm','prepreg_mm','copper_mm','Dk','mesh_mm','differential_ohm'])
        for label,w,g,h,er in [
                ('previous straight',.15,.20,.11,4.5),
                ('new straight',.18,.21,.11,4.5),
                ('new diagonal',.18,.55/2**.5-.18,.11,4.5),
                ('thin prepreg',.18,.21,.095,4.5),
                ('thick prepreg',.18,.21,.125,4.5),
                ('lower Dk',.18,.21,.11,4.1),
                ('narrow etch',.165,.225,.11,4.5),
                ('wide etch',.195,.195,.11,4.5)]:
            for step in [.005,.0025]:
                out.writerow([label,w,round(g,5),h,.035,er,step,round(odd(w,g,h,.035,er,step),2)])
