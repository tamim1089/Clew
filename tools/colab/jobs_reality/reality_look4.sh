date +%T; tail -n 25 /content/logs/jobs.log | cut -c1-240; tail -5 /content/logs/ctl.log | cut -c1-200; ls -lat --time-style=+%T /content/clew/data/oneside | grep -E "G50[0-9]" | head -14; echo END
