# stop only my own two waiting scripts, by id, so that no new 16 million run starts; a python run that is on the card now ends by itself
date; ps -eo pid,ppid,etimes,args | grep -E "people_(table|union)\.sh|people_v4_rays.py" | grep -v grep
for p in $(pgrep -f "cpu_jobs/.*people_(table|union)\.sh"); do echo "stopping my script, id $p: $(tr '\0' ' ' </proc/$p/cmdline)"; kill $p; done
sleep 2; echo "still there:"; ps -eo pid,etimes,args | grep -E "people_(table|union)\.sh|people_v4_rays.py" | grep -v grep; nvidia-smi --query-compute-apps=pid,used_memory --format=csv; ls -l /content/p4r/f; echo END
