# stop the last own python part (people_v4_echo.py from /content/p4r/line), by id, after checking its command; then list
date; P=220888; ps -o args= -p $P | grep -q "/content/p4r/line/people_v4_echo.py" && kill $P; sleep 5; ps -o args= -p $P | grep -q "/content/p4r/line/people_v4_echo.py" && kill -9 $P; sleep 2
echo "left of mine: [$(pgrep -af '/content/p4r/|cpu_jobs/(done/)?people_(line|more|miss|oneway)' | cut -c1-120)]"; ls -la /content/p4r/part_* 2>/dev/null; date; echo END
