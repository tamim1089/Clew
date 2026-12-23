cd /home/hex/Clew; S=/home/hex/ai-bridge/slot.sh
for s in west front; do $S python3 sim/lab/raven_now.py copy $s; done
for s in west front; do $S python3 sim/lab/raven_now.py jit $s 0 0; for mm in 5 10; do for k in 1 2 3; do $S python3 sim/lab/raven_now.py jit $s $mm $k; done; done; $S python3 sim/lab/raven_now.py jit $s 100 1; done
echo DONE
