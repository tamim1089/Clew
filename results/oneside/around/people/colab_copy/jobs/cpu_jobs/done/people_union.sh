while pgrep -f people_table.sh >/dev/null; do sleep 3; done
cd /content/clew; rm -f /content/p4r/f/old64*; nice -n 10 python3 -W ignore sim/lab/people_v4_rays.py union /content/p4r/f/*.npz; echo END
