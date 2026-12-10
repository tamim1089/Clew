source ~/sounding-env/bin/activate
while pgrep -f "sim/people2.py run S+N S+E" > /dev/null; do sleep 5; done
cp people2/people2.json people2/people2_k20.json
CLEW_KTEST=100 python sim/people2.py run S+N > people2/run_SN_k100.log 2>&1
python sim/people2.py fig > people2/fig.log 2>&1
