# On Colab, through tools/colab/job.sh: makes the picture stack (doors5_vol.py) of every practice villa G501 to G540 as soon as its scans are there, one at a time, under nice. Never touches G401 to G440.
# UNTIL="12:00" (UTC, machine clock) ends the loop. A villa is made again when more of its scans have arrived.
cd /content/clew; O=/content/out/data/doors_vol; mkdir -p $O; END=$(date -d "${UNTIL:-+80 minutes}" +%s); export GPU=1
while [ $(date +%s) -lt $END ]; do for n in $(seq 501 540); do v=G$n; k=$(ls data/oneside | grep -cE "^walk_A_bnd_h_(west|east|back|front)(foot|low)?_v$v\.npz$"); h=$(cat $O/.$v 2>/dev/null || echo 0)
  ok=1; for s in west east back; do for r in foot low ""; do [ -s data/oneside/walk_A_bnd_h_$s${r}_v$v.npz ] || ok=0; done; done
  [ $ok = 1 ] && [ $k -gt $h ] && sleep 8 && VILLA=$v nice -n 10 python3 -W ignore sim/lab/doors5_vol.py data/oneside /tmp && mv /tmp/$v.npz $O/$v.npz && echo $k > $O/.$v; done; sleep 20; done; ls $O | wc -l
