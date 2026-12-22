import sys,re,numpy as np
D=sys.argv[1]; R=[]
for l in open(D+"/pick.txt"):
    t,g,h=l.split(); H=open(f"{D}/{t}.hea").read().splitlines(); fs,n=float(H[0].split()[2]),int(H[0].split()[3]); x=np.fromfile(f"{D}/{t}.dat","<i4").reshape(-1,8).astype(float); c=[]
    for k,s in enumerate(H[1:9]): m=re.search(r" 32 ([\d.]+)\((-?\d+)\)",s); c.append((x[:,k]-float(m[2]))/float(m[1]))
    y=np.array(c[6:8])*10; y=y-y.mean(1)[:,None]; f=np.fft.rfftfreq(y.shape[1],1/fs); Y=np.fft.rfft(y); w=2*np.pi*f; hc=.56*float(h)/100; w2=9.81/(1.1*hc); com=1/(1+w*w/w2)          # inverted pendulum: body centre from pressure point (Caron 1997 form; 1.1 = my value for the inertia term)
    b=lambda Z,a,e: np.sqrt((np.abs(Z[:,(f>=a)&(f<e)])**2).sum(1)*2)/y.shape[1]
    vel=np.sqrt((np.abs(Y*com*w)[:,(f<5)]**2).sum(1)*2)/y.shape[1]
    R.append((g=="Young",*b(Y,.001,20),*b(Y*com,.001,20),*b(Y*com,.001,.4),*b(Y*com,.05,.4),*b(Y*com,.4,5),*vel,y.shape[1]/fs))
R=np.array(R); q=lambda v:np.quantile(v,[.1,.5,.9]).round(1).tolist()
print("people",len(R),"seconds",set(R[:,-1]))
for nm,k in (("pressure point, all",1),("body centre, all",3),("body centre, up to 0.4 Hz",5),("body centre, 0.05 to 0.4 Hz",7),("body centre, over 0.4 Hz",9),("body centre speed mm/s",11)):
    for g,s in ((R[:,0]==1,"young"),(R[:,0]==0,"older")): print(f"{nm:30s} {s}: rms mm 10 50 90 %  COPx {q(R[g,k])}  COPy {q(R[g,k+1])}")
np.save(sys.argv[2],R)
