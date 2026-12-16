"""Run with Python 3 + numpy. Deterministic centred SVPWM fit study. Units A, V, Hz, s."""
import numpy as np, math,csv
from pathlib import Path
out=Path(__file__).resolve().parent
def envelope():
    # One electrical sextant by three-phase symmetry. The voltage reference
    # is constant over a carrier. For a floating star neutral subtract the
    # instantaneous mean pole voltage. Sort duty to get the seven intervals.
    a=np.deg2rad(np.linspace(0,60,121))[:,None]+np.array([0,-2*math.pi/3,2*math.pi/3])
    v=np.cos(a)/np.sqrt(3)
    mi=np.linspace(0,1,101)
    v=mi[:,None,None]*v
    d=.5+v-.5*(v.max(2,keepdims=True)+v.min(2,keepdims=True))
    edges=np.sort(np.concatenate([0*d[:,:,:1],(1-d)/2,(1+d)/2,np.ones_like(d[:,:,:1])],axis=2))
    dt=np.diff(edges,axis=2)
    state=(np.abs((edges[:,:,1:]+edges[:,:,:-1])-1)[:,:,:,None]<d[:,:,None,:]).astype(float)
    u=state-state.mean(3,keepdims=True)-v[:,:,None,:]
    dint=np.cumsum(dt[:,:,:,None]*u,axis=2)
    assert abs(dint[:,:,-1]).max()<1e-10
    ri=np.ptp(dint,axis=2).max()
    q=rms=idc=0
    for lag in np.arange(-90,91,2):
        i=np.cos(a-np.deg2rad(lag))
        r=(state*i[None,:,None,:]).sum(3)
        avg=(r*dt).sum(2,keepdims=True)
        ripple=r-avg
        integral=np.cumsum(ripple*dt,axis=2)
        assert abs(integral[:,:,-1]).max()<1e-10
        q=max(q,np.ptp(integral,axis=2).max())
        rms=max(rms,np.sqrt((ripple**2*dt).sum(2).mean(1).max()))
        idc=max(idc,avg.max())
    return ri,q,rms,idc
def loss(large,I=10,f=100e3,V=36,hot=True,td=15e-9,vrev=2,slew=25):
    # TI page 17 equations 3-5 with sine-averaged |I| and a dead-time scenario.
    R,Qg,factor,E24,_=[(4.35,7.3,1.39,.16,.21),(2.65,12,1.22,.27,.35)][int(large)]
    ia=I*2*math.sqrt(2)/math.pi
    e=E24*(V/24)**2  # Constant energy-equivalent capacitance scenario
    return np.array([3*I*I*R*.001*(factor if hot else 1),3*V*ia*(V/slew)*1e-9*f,
        3*2*e*1e-6*f,3*2*Qg*1e-9*5*f,3*ia*vrev*2*td*f])
def equal(I,f,V,hot,series=0):
    target=loss(False,I,f,V,hot).sum()+series*I*I
    lo,hi=0,60
    for _ in range(50):
        x=(lo+hi)/2
        if loss(True,x,f,V,hot).sum()+series*x*x<target:lo=x
        else:hi=x
    return (lo+hi)/2
if __name__=='__main__':
    ri,q,rms,idc=envelope()
    print('L ripple, charge, cap RMS and DC coefficients',ri,q,rms,idc)
    with open(out/'PWM-study.csv','w',newline='') as csvfile:
        w=csv.writer(csvfile,lineterminator='\n')
        w.writerow('Vbus_V phase_Arms Tj_C carrier_kHz variant conduction_W overlap_W Coss_W gate_W dead_W bridge_sum_W equal_R026_Arms equal_R026_with_two_1mOhm_shunts_Arms C_uF_for_0.5Vpp bus_Vpp_32uF cap_Arms Ipp_10uH Ipp_25uH Ipp_50uH Ipp_100uH'.split())
        for v in (36,42):
            for i in (2,5,10,12,15,20/math.sqrt(2)):
                for hot in (False,True):
                    for k in (40,50,60,75,80,100,120,125,150,160,175,200,225,250,300):
                        f=k*1000
                        for big in [False,True]:
                            p=loss(big,i,f,v,hot)
                            charge=q*i*math.sqrt(2)/f*1e6
                            row=[*p,p.sum(),equal(i,f,v,hot),equal(i,f,v,hot,.002),charge/.5,charge/32,rms*i*math.sqrt(2),*[ri*v/f*1e6/L for L in (10,25,50,100)]]
                            w.writerow([v,round(i,5),100 if hot else 25,k,'R026' if big else 'R044',*[round(x,6) for x in row]])
                            if v==42 and i==12 and k in (50,100,125,150,200,250):print(hot,k,big,*[round(x,3) for x in row])
