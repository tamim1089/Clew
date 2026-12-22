cd /content/clew; export HARD=1 OMP_NUM_THREADS=2 PYTHONPATH=sim:sim/lab VILLA=G501; mkdir -p /content/out/data/doors_fix; date +%T
nice -n 10 python3 -W ignore - <<'P'
import numpy as np,villa as V,doors5_vol as T,doors6_solve as S,doors6_wall as D
t=T.truth(); Dp=t['D']; print('D',Dp,'EXT_T',V.EXT_T,'eps',V.HB_EPS,[(w['name'],w['axis'],round(w['at'],2),w.get('t')) for w in V.WALLS if w['name'].startswith('g_') or w['name'] in('back','front','west','east')])
own=lambda s,at:dict(west=at,east=15-at,back=Dp-at)[s]; off=np.arange(-.5,.501,.05); print('offsets',off.round(2).tolist())
for s in ('west','east','back'):
    sc=D.scans('data/oneside','G501',s); L=[(own(s,w['at']),w['a'],w['b']) for w in t['walls'] if (w['axis']=='x')==(s=='back')]
    sel={n:[h for h in sc if a<=h<=b] for n,a,b in (('foot',0,.7),('low',1.4,1.85),('mid',1.95,2.4),('top',2.8,3.3))}
    for d,a,b in sorted(L)+[(0.,1.,(15 if s=='back' else Dp)-1.)]:
        if d>12.2 or b-a<1.5: continue
        u=np.arange(a+.05,b,.1); late=.087*sum(((u>p)&(u<q)).astype(float) for w,p,q in L if w<d-.1)+np.zeros(len(u))
        for n,hs in sel.items():
            E=[]; P=[]
            for o in off:
                r=[S.solve(sc[h][0],sc[h][1],sc[h][2],sc[h][3],d+o+sc[h][4],u,late,V.HB_EPS,V.EXT_T if d>0 else 0) for h in hs[:2]]; E.append(np.mean([q[1] for q in r])); P.append(np.mean([10*np.log10(np.median(np.abs(q[0])**2)) for q in r]))
            print(s,'depth',round(d,2),'from',round(a,1),'to',round(b,1),n,'best shift',round(off[int(np.argmax(E))],2),'explained',(100*np.array(E)).round().astype(int).tolist(),'level at best',round(P[int(np.argmax(E))],1),flush=True)
P
GPU=1 nice -n 10 python3 -W ignore sim/lab/doors5_vol.py data/oneside /content/out/data/doors_fix; date +%T; echo END
