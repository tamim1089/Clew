#!/usr/bin/env python3
"""Finch: repo checks for audit group 15. Read only. Usage: .venv/bin/python docs/debate/agents/finch/audit.py"""
import glob, os, re, subprocess, numpy as np
os.chdir("/home/hex/Clew")
MARKS = ("paths_wanted", "spec_table", "s_fix", "edge_fix", "edge_mix", "joints", "rim_pairs", "edge_tones", "short_bounces", "seams", "ray_share", "diffraction")
raw = glob.glob("results/neon/raw_*.npz"); none = [f for f in raw if not set(np.load(f).files) & set(MARKS)]
print(f"P8.2.17 raw scans {len(raw)}, with no repair mark at all: {len(none)}")
w = [l for l in subprocess.run(["pgrep", "-af", "claude_queue/watch.py"], capture_output=True, text=True).stdout.splitlines() if "zsh" not in l]
print(f"P10.8.14 watch.py processes: {len(w)}"); [print("   ", l) for l in w]
print("P10.7.18 watch.py compares a checksum:", "sha256" in open("tools/colab/claude_queue/watch.py").read())
UNIT = r"%|\bm\b|\bcm\b|\bmm\b|dB|Hz|\bW\b|USD|AED|\bs\b|min|hour|house|of \d|wall|mark|found|time|row|cases|places"
bad = []; head = ""
for f in ["README.md", "docs/debate/agents/finch/tries.md", "docs/debate/agents/finch/dead.md"]:
    prev = ""
    for l in open(f):
        if l.startswith("|"):
            if not prev.startswith("|"): head = l
            elif not l.startswith("|--") and not l.startswith("|---"):
                for c, h in zip(l.split("|")[2:-1], head.split("|")[2:-1]):
                    if re.search(r"\d", c) and not re.search(UNIT, c + " " + h) and "share" not in h: bad.append((f, c.strip()[:60]))
        prev = l
print(f"P10.6.13 table cells with a number and no unit: {len(bad)}"); [print("   ", b) for b in bad[:8]]
