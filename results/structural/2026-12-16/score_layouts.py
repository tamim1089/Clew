import json,os,sys,time
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path('sim').resolve()))
import oneside as o
v=os.environ['VILLA']
with np.load('/tmp/walk_A_bnd_layout'+v+'.npz') as f:
 h,t,r,freq=(f[k] for k in ('H','tx','rx','freqs'))
results={}
for name in ['fixed','walk']:
 mask=np.ones(len(t),bool) if name=='walk' else ((abs(t[:,0]-7.4)<=.225)&(abs(r[:,0]-7.4)<=.225))
 o.load=lambda case:(h[mask],t[mask].astype(float),r[mask].astype(float),freq)
 start=time.monotonic()
 m,ys,xc=o.wall_map('A_bnd')
 with np.errstate(invalid='ignore',divide='ignore'):
  det=o.detect(m,ys)
 scores=o.score_walls(det,xc)
 scores.update(pairs=int(mask.sum()),elapsed_s=time.monotonic()-start)
 if name=='walk':
  o.STATICS['A_bnd'],_=o.facade_statics(*o.load('A_bnd'),'A_bnd')
  m,ys,xc=o.wall_map('A_bnd')
  det=o.detect(m,ys)
 prof=m.sum(0)
 b=(ys>-2.6)&(ys<-.5)
 face=abs(ys)<.3
 gap=float(ys[face][prof[face].argmax()]-ys[b][prof[b].argmax()]) if prof[b].max()>1e-3*prof[face].max() else None
 walls,_,_=o.clean_walls(det,xc,rev_gap=gap)
 scores['cleaned']=o.score_segments(walls,xc)
 results[name]=scores
Path('results/structural/2026-12-16/layout-'+v+'.json').write_text(json.dumps(results,indent=2)+'\n')
