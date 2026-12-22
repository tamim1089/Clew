cd /content/clew; export HARD=1 OMP_NUM_THREADS=2 PYTHONPATH=sim:sim/lab; ls /content/fewrays | grep -oE "h_(west|east|back|front)(foot|low)?_vG[0-9]+" | sort | tr '\n' ' '; echo; ls /content/oldedge/raw | tr '\n' ' '; echo; ls -la /content/clew/data/oneside/walk_*.npz
V=$(ls /content/fewrays | grep -E "h_(west|east|back)(foot|low)?_vG" | grep -oE "vG[0-9]+" | sort | uniq -c | sort -rn | awk '$2!~/vG4[0-3][0-9]$/{print substr($2,2);exit}'); echo "villa $V"; date +%T
VILLA=$V nice -n 10 python3 -W ignore sim/lab/doors6_wall.py /content/fewrays /tmp/w6.json; date +%T; echo END
