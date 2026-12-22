#!/bin/bash
# People paths, 32 places, ground floors first, then upper floors, plus the still house. One trace at a time. Finished files are skipped; no new file is started after 70 min (the farm stops jobs at 90), then the last line is PART and the job is sent again.
cd /content/clew; mkdir -p /content/p4; export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=sim:sim/lab OMP_NUM_THREADS=2
ps -eo pid,args | grep people_trace_a.sh | grep -v grep; pkill -f "done/people_trace_a.sh"          # my own older job with four villas; the floor it is tracing is finished first
while pgrep -f "lab/people_v[34]_paths.py" >/dev/null; do sleep 5; done
late() { [ $SECONDS -gt 4200 ] && { echo "PART a"; exit 0; }; }
for f in 0 1; do for v in G501 G502; do
 [ -s /content/p4/paths_${v}_$f.npz ] || { late; VILLA=$v FLOOR=$f python3 -W ignore sim/lab/people_v4_paths.py || echo "FAILED $v $f"; }
 [ -s /content/p4/still_$v.npz ] || { late; ALL28=1 VILLA=$v python3 -W ignore sim/lab/people_v3_paths.py | tail -n 2; }
done; done; echo "END a"
