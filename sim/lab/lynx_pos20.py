"""Lynx: position error shared by one stop, from 20 m, aimed G502 scans, frozen rule (crane_far_v4 lines, limit -32). Simulated, one house. In memory. python sim/lab/lynx_pos20.py <west|front>"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
exec(open("sim/lab/lynx_now.py").read().split("CASES =")[0].split('"""', 2)[2])
_, stop = np.unique(z["tx"][:, 0].round(3), return_inverse=True)
for mm in (10, 30):
    for seed in (1, 2):
        e = np.random.default_rng(seed).normal(0, mm / 1000, stop.max() + 1)[stop]; p = f"mem/raw_hollow_G502_{side}_far20_pole_lynxpos.npz"; MEM.clear()
        MEM[p] = dict(z, H_hollow=(H * np.exp(4j * np.pi * np.outer(e, z["freqs"]) / 299792458.)).astype(np.complex64))
        q = V4._load(p); q["lim"] = -32.; M = V4.lines(q, "C"); s, w, t, d = R.score(q, M)
        line = f"{side:5s} | {mm} mm per stop, seed {seed} | shown {s:.2f} wrong {w:.2f} of {d:.1f} m | walls moved 1 m {R.score(q, M, 1.)[0]:.2f}"
        print(line, flush=True); open("docs/debate/agents/lynx/pos20_out.txt", "a").write(line + "\n")
