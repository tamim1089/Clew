# handover: stop only the jobs of the people agent, copy its code and small results home, list what stays here. Nothing is deleted
date; tree() { local c; for c in $(pgrep -P $1); do echo $c; tree $c; done; }
A=""; for n in people_line people_more people_miss people_oneway; do for p in $(pgrep -f "^bash /content/cpu_jobs/done/$n\.sh$"); do A="$A $p $(tree $p | tr '\n' ' ')"; done; done
for p in $A; do echo "stopping: $(ps -o pid=,etimes=,args= -p $p | cut -c1-150)"; done; [ -n "$A" ] && kill $A; sleep 4; for p in $A; do kill -0 $p 2>/dev/null && kill -9 $p; done
mkdir -p /content/p4r/not_started; for n in people_line people_more people_miss people_oneway; do [ -f /content/cpu_jobs/$n.sh ] && mv /content/cpu_jobs/$n.sh /content/p4r/not_started/ && echo "never started: $n"; done
O=/content/out/results/oneside/around/people/colab_copy; mkdir -p $O; cd /content
find p4r -type f -size -3M ! -name "*.pyc" ! -name "*.lock" | tar czf $O/p4r_small.tgz -T -; tar tzf $O/p4r_small.tgz | wc -l; ls cpu_jobs/done | grep "^people_" > /dev/null && tar czf $O/people_jobs.tgz cpu_jobs/done/people_*.sh logs/cpu/people_*.log
{ echo "== p4r over 3 MB"; find p4r -type f -size +3M -printf "%s %TH:%TM %p\n"; echo "== path files"; find p4 p4s3 p4s2 p4s p3 -maxdepth 2 -type f -printf "%s %TH:%TM %p\n" 2>/dev/null; echo "== results of the people part"; find out/results/oneside/around/people -type f -printf "%s %TH:%TM %p\n"; } > $O/inventory.txt; ls -la $O; echo "== part files"; ls -la p4r/part_*.jsonl p4r/check_*.jsonl 2>/dev/null; for f in p4r/part_*.jsonl; do echo "$f $(wc -l < $f) lines"; done
echo "-- left of mine:"; pgrep -af "people_v4_|people_card" | cut -c1-120; date; echo END
