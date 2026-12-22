import sys,json,pickle,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
st,jd,out=sys.argv[1:4]; vs=sys.argv[4:]; fig,ax=plt.subplots(1,len(vs),figsize=(8*len(vs),6.6),squeeze=False)
for a,v in zip(ax[0],vs):
    C=pickle.load(open(f'{st}/{v}.pkl','rb')); J=json.load(open(f'{jd}/{v}.json')); W,D=C['W'],C['DEPTH']; a.plot([0,W,W,0,0],[0,0,D,D,0],'k',lw=3)
    for n,x,at,p,q in C['truth']['walls']: a.plot(*(([p,q],[at,at]) if x=='x' else ([at,at],[p,q])),color='#bbb',lw=7,solid_capstyle='butt')
    for x in 'xy':
        for r in C['R'][x]: a.plot(*(([r[1],r[2]],[r[0]]*2) if x=='x' else ([r[0]]*2,[r[1],r[2]])),color='k',lw=1.5)
    for t in C['truth']['doors']: a.plot(*(([t['a'],t['b']],[t['at']]*2) if t['axis']=='x' else ([t['at']]*2,[t['a'],t['b']])),color='#f5a623' if t['shut'] else '#7ed321',lw=9,alpha=.6,solid_capstyle='butt')
    for p in C['truth']['pieces']: b=p['box']; a.add_patch(plt.Rectangle((b[0],b[2]),b[1]-b[0],b[3]-b[2],fc='#ddd',ec='#999')); a.text(b[0],b[2]+.05,p['name'],fontsize=7,color='#777')
    for b in J['box_detail']: q=b['box']; a.add_patch(plt.Rectangle((q[0],q[2]),q[1]-q[0],q[3]-q[2],fill=False,ec='r' if b['height']>1.4 else 'b',lw=2,ls='-' if b['depth_seen'] else '--')); a.text(q[0],q[3]+.05,f"{b['kind']} {b['p']}",fontsize=7,color='r' if b['height']>1.4 else 'b')
    for d in J['doorway_detail']: g=d['gap']; o=.15; a.plot(*(([g[2],g[3]],[g[1]+o]*2) if g[0]=='x' else ([g[1]+o]*2,[g[2],g[3]])),color='#d0021b' if d['kind']=='shut' else '#0a7a0a',lw=3); a.text(*((g[2],g[1]+.25) if g[0]=='x' else (g[1]+.25,g[2])),f"{d['kind']} {d['p']}",fontsize=7)
    a.set_aspect('equal'); a.set_title(f"{v} grey: real (orange shut, green open). Lines: found. blue low, red tall, solid: depth seen",fontsize=8)
plt.tight_layout(); plt.savefig(out,dpi=75)
