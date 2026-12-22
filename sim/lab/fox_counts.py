"""Fox: unknowns in villa G502, antenna places in the stored scans, windows per side."""
import os,sys
os.environ.update(HARD="1",VILLA="G502"); sys.path[:0]=["sim"]
import numpy as np, villa as V
for fl,z in (("ground",0.),("upper",3.5)):
    inn=[w for w in V.WALLS if w.get('grp')=='in' and abs(w['z'][0]-z)<.1]
    fur=[f for f in V.FURNITURE if abs((f['box'][4]>=3.5)-(z>0))<.5 and f['cls'] not in ('door','duct','gate')]
    L=sum(w['b']-w['a']-sum(d[1]-d[0] for d in w['doors']) for w in inn)
    doors=sum(len(w['doors']) for w in inn)
    cls={}
    for f in fur: cls[f['cls']]=cls.get(f['cls'],0)+1
    print(fl,"inner wall pieces",len(inn),"metres without doorways %.1f"%L,"doorways",doors,"furniture",len(fur),cls,"mats",sorted({f['mat'] for f in fur}))
    print("  wall lengths",[round(w['b']-w['a'],2) for w in inn],"short(<1m)",sum(w['b']-w['a']<1 for w in inn))
    for w in inn:
        segs=[];a=w['a']
        for d in sorted(w['doors']): segs.append(d[0]-a); a=d[1]
        segs.append(w['b']-a); print("   ",w['name'],"solid pieces",[round(s,2) for s in segs])
for s,l in V.OUT['windows'].items(): print(s,"ground windows",sum(w[2]<3.5 for w in l),"area %.1f m2"%sum((w[1]-w[0])*(w[3]-w[2]) for w in l if w[2]<3.5),"doors",V.OUT['doors'][s])
print("SLAB_T",V.SLAB_T,"INT_T",V.INT_T,"rooms?",[k for k in V.HARD_INFO] if isinstance(V.HARD_INFO,dict) else V.HARD_INFO)
for s in ("east","west","back","front"):
    d=np.load(f"results/neon/raw_hollow_G502_{s}_hood05_fb40.npz"); t=d['tx']
    a=1 if s in('east','west') else 0
    H=d['H_hollow']; P=(np.abs(H)**2).mean()
    print(s,"rows",len(t),"x %.2f..%.2f y %.2f..%.2f z %s"%(t[:,0].min(),t[:,0].max(),t[:,1].min(),t[:,1].max(),np.unique(np.round(t[:,2],2))[:6]),"places along side",len(np.unique(np.round(t[:,a],2))))
    d2=f"results/neon/raw_hollow_G502_{s}_d100_none_fb40.npz"
    if os.path.exists(d2):
        d=np.load(d2);t=d['tx'];r=d['rx'];F=d['freqs'];H=d['H_hollow']
        h=np.fft.ifft(H*np.hanning(len(F)),n=4096,axis=1);ax=np.arange(4096)/4096/(F[1]-F[0])*3e8/2
        p=(np.abs(h)**2).mean(0);sel=(ax>.3)&(ax<2);print("   1 m scan: tx x",np.round(np.unique(t[:,0])[:3],2),"strongest echo at %.2f m"%ax[sel][p[sel].argmax()])
