# stop only the four detector jobs of the people agent and what they started, by process id
date; tree() { local c; for c in $(pgrep -P $1); do echo $c; tree $c; done; }
A=""; for n in people_low people_echo people_sum3 people_sum2; do for p in $(pgrep -f "^bash /content/cpu_jobs/done/$n\.sh$"); do A="$A $p $(tree $p | tr '\n' ' ')"; done; done
for p in $A; do echo "mine: $(ps -o pid=,ppid=,etimes=,args= -p $p | cut -c1-140)"; done
[ -n "$A" ] && kill $A; sleep 4; for p in $A; do kill -0 $p 2>/dev/null && { echo "still there $p, kill -9"; kill -9 $p; }; done; sleep 1
rm -f /content/cpu_jobs/people_{sum2,sum3,echo,low}.sh
echo "-- left of mine:"; pgrep -af "people_v4_(sum|echo)\.py|people_card\.sh" | cut -c1-140; echo "-- turned scan:"; pgrep -af upper_turned_west | cut -c1-140; tail -3 /content/logs/cpu/upper_turned_west.log | cut -c1-160; ls /content/out/results/oneside/around/people/v4/s3/sum | tr '\n' ' '; date; echo END
