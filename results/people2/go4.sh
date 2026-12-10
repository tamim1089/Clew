source ~/sounding-env/bin/activate
while pgrep -f "people2.py solo 4.5" > /dev/null; do sleep 5; done
python sim/people2.py solo 1.5 > people2/solo_1.5.log 2>&1
