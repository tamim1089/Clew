# Wolf: houses FIRST, FIRST+3, ... one after another through slot.sh; stops by itself after 9 minutes or at 21:36. No waiting.
cd /home/hex/Clew; export MALLOC_ARENA_MAX=1 CUDA_VISIBLE_DEVICES= VILLA=G501 P4ROOT=/dev/shm/wolf/p4s3 T=120 MOVE=measured PYTHONPATH=sim:sim/lab
S=/home/hex/ai-bridge/slot.sh; end=$(( $(date +%s) + 540 )); stop=$(date -d 21:36 +%s); [ $stop -lt $end ] && end=$stop
N=$1
while [ $(( $(date +%s) + 45 )) -lt $end ]; do
  if [ -f docs/debate/agents/wolf/two_$N.json ]; then N=$((N+3)); continue; fi
  if [ -f /dev/shm/wolf/h$N.json ]; then $S /usr/bin/python3 -u sim/lab/wolf_two.py count $N | cut -c1-200; [ -f docs/debate/agents/wolf/two_$N.json ] || { echo count failed $N; N=$((N+3)); }
  else out=$($S /usr/bin/python3 -u sim/lab/wolf_two.py build $N 2>&1); echo "$out" | tail -2 | cut -c1-200; echo "$out" | grep -qE '^(built|more)' || N=$((N+3)); fi
done
echo stopped at $N $(date +%T)
