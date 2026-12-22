import sys;sys.path[:0]=['/home/hex/Clew/sim/lab']
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, doors5_ceiling as C
V=C.Villa('/home/hex/Clew/data/doors_vol/%s.npz'%sys.argv[1]); fig,ax=plt.subplots(3,3,figsize=(22,17))
for r,s in enumerate(C.SIDES):
    far,deep=V.size(s)
    for c,(n,hs) in enumerate((('foot 0.35-0.65',slice(0,3)),('door height 1.5-1.8',slice(3,6)),('above doors 2.3-2.8',slice(8,12)))):
        I=V.I[s][1][hs].mean(0); I=I-np.median(I,0,keepdims=True); a=ax[r,c]; a.imshow(I.T,origin='lower',extent=(0,far,0,I.shape[1]*C.DY),cmap='gray_r',vmin=0,vmax=25,aspect='equal'); a.set_title(f'{sys.argv[1]} {s} {n}',fontsize=9)
        for d,p,q,ds in V.walls(s):
            a.plot([p,q],[d-.12]*2,c='tab:blue',lw=.7)
            for e,f,sh in ds: a.plot([e,f],[d-.12]*2,c='tab:orange' if sh else 'lime',lw=3)
        for t in V.T['things']+V.T['people']:
            if 'door' in t['name'] or t['box'][4]>1 or t['box'][2]<0: continue
            e,f,g,h=V.own(s,t['box']); a.plot([e,f,f,e,e],[g,g,h,h,g],c='red',lw=.8); a.text(e,h,t['name'],fontsize=6,color='red')
        a.set_ylim(0,min(deep,12.6))
plt.tight_layout(); plt.savefig(sys.argv[2],dpi=62)
