"""What the wrong marks of the upstairs test are: beside a real wall (0.15 to 0.35 m), at a metal air duct above the ceiling (within 0.3 m), or neither. Uses the truth, for diagnosis only. Simulated.
Usage: VILLA=G111 HARD=1 PYTHONPATH=sim:sim/lab python sim/lab/up4_wrong.py    from the project folder; prints villa, marks, wrong, beside, duct, other"""
import os,sys,numpy as np; sys.path.insert(0,'sim/lab'); import house_plan3 as H3
v=os.environ['VILLA'];D=np.load(f'results/oneside/around/up4/test/{v}.npz'); W=[w for w in H3.V.WALLS if w['name'].startswith('f_')]
du=[f['box'] for f in H3.V.FURNITURE if 'duct' in f['name'] and '_1' in f['name'] and f['box'][4]>3.5]
c=dict(marks=0,far=0,beside=0,duct=0,other=0)
for a in 'xy':
  for s,q in D[a]:
    c['marks']+=1; m=min([abs(q-w['at']) for w in W if w['axis']==a and w['a']-.05<=s<=w['b']+.05]+[9])
    if m<=.15: continue
    c['far']+=1; x,y=(s,q) if a=='x' else (q,s)
    k='beside' if m<=.35 else 'duct' if any(b[0]-.3<=x<=b[1]+.3 and b[2]-.3<=y<=b[3]+.3 for b in du) else 'other'; c[k]+=1
print(v,*c.values())
