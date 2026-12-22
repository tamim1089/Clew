grep -v bundle /content/logs/farm.log | tail -25; for f in $(find /content/logs -maxdepth 1 -type f -mmin -15); do echo "$f: $(grep -ciE 'out of memory|exhausted|Traceback' $f)"; done
for p in $(pgrep -f "around_hollow.py trace"); do echo "$p start $(ps -o lstart= -p $p) $(tr '\0' '\n' < /proc/$p/environ | grep -E '^VILLA=|^SIDE=' | tr '\n' ' ') -> $(readlink /proc/$p/fd/1)"; done; echo END
