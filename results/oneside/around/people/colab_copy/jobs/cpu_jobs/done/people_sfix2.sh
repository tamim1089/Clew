# rest of people_sfix, every single run behind the common card lock /content/gpu_test.lock, at most 5 GB; finished files are kept
exec 9>/content/p4r/sfix2.lock; flock -n 9 || { echo "a second copy, stopped"; exit 0; }
for p in $(pgrep -f "cpu_jobs/.*people_sfix\.sh"); do echo "stopping my queue script $p; a run on the card ends by itself"; kill $p; done
exec 8>/content/gpu_test.lock; flock 8; while pgrep -f "people_v4_rays.py /content/p4r/g/" >/dev/null; do sleep 1; done; flock -u 8
X=/content/p4r/frozen_sfix; cd $X
md5sum -c --quiet <<'M' || { echo "the machine has other simulator files than the laptop"; echo END; exit 1; }
26a5f3262bc6ccf91ba98972d2752de5  sim/walk.py
81528e62de3742a3e87c660d16235b77  sim/s_fix.py
ce9d6cf7e8ed605c84d665be9bd057b1  sim/ray_share.py
d335d5888c03e4429437a69d06fbafce  sim/seams.py
cfae36a27d5eafd8987e5ac3d4edb783  sim/seam_rays.py
c44594c091bb45b72b1d621492c9408d  sim/edge_fix.py
3aa6a97d054309fbd6c7d557f308f870  sim/villa.py
6c3734fcf4681ad3ea1d3dc1f6418234  sim/villa_real.py
M
export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=$X/sim:$X/sim/lab OMP_NUM_THREADS=2 VILLA=G501 RAY_SHARE=1 SPEC_TABLE=134217728 S_FIX=1; o=/content/p4r/g; mkdir -p $o
watch5() { flock 8; t0=$SECONDS; "$@" 8>&- 9>&- & p=$!; top=0
 while kill -0 $p 2>/dev/null; do m=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits | awk -F, -v p=$p '$1==p{print $2+0}'); [ "${m:-0}" -gt $top ] && top=$m; [ "${m:-0}" -gt 5120 ] && { echo "over 5 GB ($m MiB), stopped my own run $p"; kill $p; }; sleep 1; done; wait $p || echo "FAILED $*"; flock -u 8; echo "   most card memory $top MiB, $((SECONDS - t0)) s with the card"; sleep 2; }
r() { [ -s $o/p$1_${2}M_d$3_s$4.npz ] && { echo "have p$1 ${2}M d$3 s$4"; return; }; NAR=1 RB=8 MAX_PATHS=2400000 RAY_PASS=$1 RAYS=${2}000000 DEPTH=$3 SEED=$4 watch5 python3 -W ignore sim/lab/people_v4_rays.py $o/p$1_${2}M_d$3_s$4.npz; }
r 0.5 8 6 42; r 0.5 8 8 42; echo "CHECK depth 6 against 8 with the repair"; python3 -W ignore sim/lab/people_v4_same.py $o/p0.5_8M_d6_s42.npz $o/p0.5_8M_d8_s42.npz
r 0.8 8 8 42; r 0.7 8 8 42; r 0.5 8 8 7; r 0.7 8 8 7; r 0.8 8 8 7; r 0.8 8 12 42; r 0.8 8 6 42; r 0.8 4 8 42; r 0.7 4 8 42; r 0.5 4 8 42; r 0.9 8 8 42
nice -n 10 python3 -W ignore sim/lab/people_v4_rays.py union $o/*.npz; echo SETDONE
echo "TIME of one place (back 7.5 m, 16 antennas, 82 body points), 8 million rays, p 0.8, depth 8; senders and receivers in one call"
for c in "4 16" "2 16" "1 16" "2 41" "1 41" "1 82"; do set -- $c; echo "senders $1 receivers $2"; ONE=2 FLOOR=0 OUTDIR=/content/p4r/time RAY_PASS=0.8 RAYS=8000000 DEPTH=8 NA=$1 NB=$2 MAX_PATHS=$((140000*$2)) watch5 python3 -W ignore sim/lab/people_v4_paths.py; done; echo END
