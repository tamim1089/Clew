source ~/sounding-env/bin/activate
python sim/people2.py check > people2/check.log 2>&1
python sim/people2.py run S+N S+E all4 > people2/run.log 2>&1
