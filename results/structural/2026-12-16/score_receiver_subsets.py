from pathlib import Path
import json, os, sys
import numpy as np
sys.path.insert(0,str(Path('sim').resolve()))
import oneside as o
layout=os.environ['VILLA']
with np.load('/tmp/walk_A_bnd_layout'+layout+'.npz') as data:
    h,t,r,f=(data[k] for k in ('H','tx','rx','freqs'))
rows=[]
for x in [1.4,3.4,5.4,7.4,9.4,11.4,13.4]:
    footprint=(abs(t[:,0]-x)<=.225)&(abs(r[:,0]-x)<=.225)
    rx_columns=np.unique(r[footprint,0])
    for stride in [1,2]:
        keep=footprint & np.isin(r[:,0],rx_columns[::stride])
        o.load=lambda case:(h[keep],t[keep].astype(float),r[keep].astype(float),f)
        m,ys,xc=o.wall_map('A_bnd')
        with np.errstate(invalid='ignore',divide='ignore'):
            det=o.detect(m,ys)
        score=o.score_walls(det,xc)
        rows.append(dict(x=x,stride=stride,pairs=int(keep.sum()),per_wall_raw=score['per_wall_found'],raw_ghost=score['ghost'],detections=len(det)))
Path('results/structural/2026-12-16/cost-check-'+layout+'.json').write_text(json.dumps(rows,indent=2)+'\n')
