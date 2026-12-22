# stop one leftover process of the people agent (189600, people_card.sh from people_line), after checking it is that one
date; P=189600; if ps -o args= -p $P | grep -q "/content/p4r/line/people_card.sh"; then K=$(pgrep -P $P); ps -o pid,etimes,args -p $P $K | cut -c1-140; kill $P $K; sleep 3; fi
echo "-- left of mine:"; pgrep -af "/content/p4r/|/content/cpu_jobs/(done/)?people_(line|more|miss|oneway)" | cut -c1-140
echo "-- waiting jobs of mine:"; ls /content/cpu_jobs/people_*.sh 2>/dev/null
echo "-- line folder"; ls -la --time-style=+%H:%M /content/p4r/line /content/p4r/miss /content/p4r/ow /content/p4r/more 2>/dev/null | grep -v pyc; for f in $(find /content/p4r/line /content/p4r/miss /content/p4r/more -name "*.jsonl" 2>/dev/null); do echo "$f $(wc -l < $f) lines"; done
echo "-- partial results"; find /content/out/results/oneside/around/people/v4/s3 -name "*.jsonl" -printf "%TH:%TM %s %p\n" | sort | tail -40; date; echo END
