#!/bin/bash
# best, middle (6th of 10) and worst of G111 to G120 by share of inner wall found on the ground floor; ties: less false wall, then more metres
cd /home/hex/Clew; O=results/figures/app/final; T=/tmp/clew_final_shots; mkdir -p $T; rm -f $T/*.png
P=$(python3 - <<'P'
import json
r=[]
for i in range(111,121):
    w=json.load(open(f'app/villas/G{i}.json'))['floors'][0]['wall_score']; r.append((-w[0]/w[1],w[3],-w[0],f'G{i}'))
r.sort(); q=[]
for i in range(101,110):
    d=json.load(open(f'app/villas/G{i}.json')); F=d['floors'][0]
    if F.get('people_score') and len(d['floors'])>1: w=[sum(f['wall_score'][k] for f in d['floors']) for k in (0,1,3)]; q.append((-(w[0]-w[2])/w[1],f'G{i}'))
U=[]; used={r[k][3] for k in (0,5,9)}
for i in list(range(111,121)):
    d=json.load(open(f'app/villas/G{i}.json'))
    if len(d['floors'])>1 and f'G{i}' not in used: w=d['floors'][1]['wall_score']; U.append((-w[0]/w[1],f'G{i}'))
print(r[0][3],r[5][3],r[9][3],min(q)[1],*([min(U)[1]] if U else []))
P
)
taskset -c 0-2 nice -n 10 tools/shot_villa.sh $T "$P" radar real | grep -v written
python3 - $P <<'P'
import json,sys
from datetime import datetime
from PIL import Image
T='/tmp/clew_final_shots'; O='results/figures/app/final'; import glob,os
for f in glob.glob(O+'/*'): os.remove(f)
out=[f'All numbers are simulated. Test villas G111 to G120. Written {datetime.now():%Y-%m-%d %H:%M}.','Picked by share of real inner wall found on the ground floor: best, sixth of ten, worst. Ties: less wrong wall, then more metres.','people is not from that set: of G101 to G109, whose people were searched, it is the villa with both floors drawn best (metres found less metres wrong, as a share of the real wall). Its people search is a test, its walls, doorways and furniture are practice. upper_floor: of the other G111 to G120, the one with the most upstairs wall found.','Each picture: what the radar found on the left, the real villa on the right.','']
for name,v in zip(('best','middle','worst','people','upper_floor'),sys.argv[1:]):
    for s in (1440,390):
        a,b=[Image.open(f'{T}/{v}_{w}_{s}.png').convert('RGB') for w in ('radar','real')]; m=Image.new('RGB',(a.width*2+20,a.height),(29,27,23)); m.paste(a,(0,0)); m.paste(b,(a.width+20,0)); m.save(f'{O}/{name}_{v}_{s}.png')
    d=json.load(open(f'app/villas/{v}.json')); out.append(f'{name}: {v}')
    for i,F in enumerate(d['floors']):
        w=F['wall_score']; out.append(f"  {('ground','upper')[i]} floor: {w[0]} of {w[1]} m of inner wall found ({w[0]/w[1]:.0%}), {w[3]} of {w[2]} m drawn where no wall stands")
        t,q,p=F.get('thing_score'),F.get('door_score'),F.get('people_score')
        if t: out.append(f"    furniture: {t['found']} of {t['n_things']} pieces found, {t['right']} of {t['blobs']} blocks right")
        out.append(f"    doorways: {q['open_found']} of {q['open']} open and {q.get('shut_found','?')} of {q.get('shut','?')} shut ones found, {q['right']} of {q['marks']} marks right" if q else '    doorways: not scored'); out.append(f"    people: {p['found']} of {p['people']} found, {p['wrong']} false" if p else '    people: not searched') if i==0 else None
    if len(d['floors'])<2: out.append('  upper floor: not scanned')
open(O+'/numbers.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
P
