"""Caption check: numbers with units in figure captions and figure-script text must agree with the
constants and results the generators use.

Reads every line of results/figures/captions*.md and sim/figs/*.py, finds claims such as '1 to 3 GHz',
'15 cm radius', '30 cm inflation', '-12 dB rule', '46% missed', and compares each with the value read
from the generator source (file:line) or result file. Prints one line per mismatch with file:line on
both sides, a count of claims checked per rule (so a rule that matches nothing is visible), and
'CAPTIONS verified' only when there is no mismatch.

Usage, from the project root: python3 tools/caption_check.py [-v]
"""
import glob, json, os, re, sys

VERBOSE = "-v" in sys.argv
NUM = r"(-?\d+(?:\.\d+)?)"
DASH = r"\s*(?:to|–|—|-)\s*"


def src(path, pattern, group=1, cast=float):
    """Value of a constant in source: first line matching pattern. Returns (value, 'path:line')."""
    for i, line in enumerate(open(path), 1):
        m = re.search(pattern, line)
        if m:
            return cast(m.group(group)), f"{path}:{i}"
    raise SystemExit(f"caption_check: constant not found in {path}: {pattern}")


def jload(p):
    return json.load(open(p)) if os.path.exists(p) else None


def walk(x, key_has):
    """All numbers in nested JSON under keys containing key_has."""
    out = []
    if isinstance(x, dict):
        for k, v in x.items():
            if key_has in k and isinstance(v, (int, float)) and not isinstance(v, bool):
                out.append(v)
            elif key_has in k and isinstance(v, list):
                out += [u for u in v if isinstance(u, (int, float)) and not isinstance(u, bool)]
            out += walk(v, key_has)
    elif isinstance(x, list):
        for v in x:
            out += walk(v, key_has)
    return out


# ------------------------------------------------------------ generator constants (read, not imported)
f0, f0_at = src("sim/e3_scene.py", r"F0,\s*F1,\s*NF\s*=\s*([\d.e]+)")
f1, _ = src("sim/e3_scene.py", r"F0,\s*F1,\s*NF\s*=\s*[\d.e]+,\s*([\d.e]+)")
nf, _ = src("sim/e3_scene.py", r"F0,\s*F1,\s*NF\s*=\s*[\d.e]+,\s*[\d.e]+,\s*(\d+)", cast=int)
standoff, standoff_at = src("sim/e3_scene.py", r"^STANDOFF\s*=\s*([\d.]+)")
ext_t, ext_at = src("sim/building.py", r"EXT_T,\s*INT_T,\s*SLAB_T\s*=\s*([\d.]+)")
int_t, _ = src("sim/building.py", r"EXT_T,\s*INT_T,\s*SLAB_T\s*=\s*[\d.]+,\s*([\d.]+)")
fp_x, fp_at = src("sim/building.py", r"footprint=\[([\d.]+),")
fp_y, _ = src("sim/building.py", r"footprint=\[[\d.]+,\s*([\d.]+)\]")
thr, thr_at = src("sim/e4_image.py", r"^THR_DB\s*=\s*(-?[\d.]+)")
amp, amp_at = src("sim/e4_image.py", r"^AMP_DB\s*=\s*([\d.]+)")
p_rule, p_rule_at = src("sim/e4_image.py", r"detected=bool\(err < ([\d.]+)\)")
fc_e2, fc_e2_at = src("sim/e2_breath.py", r"^FC\s*=\s*([\d.e]+)")
fb, fb_at = src("sim/e2_breath.py", r"^F_BREATH,\s*T_OBS.*=\s*([\d.]+)")
t_obs, _ = src("sim/e2_breath.py", r"^F_BREATH,\s*T_OBS.*=\s*[\d.]+,\s*([\d.]+)")
radii = []
for i, line in enumerate(open("drone/common.py"), 1):
    m = re.search(r"radius=([\d.]+)\)", line)
    if m:
        radii.append((float(m.group(1)), f"drone/common.py:{i}"))
rad_at = ", ".join(a for _, a in radii)
n_runs, n_runs_at = src("drone/d3.py", r"^N_RUNS\s*=\s*(\d+)", cast=int)
shift, shift_at = src("drone/d3.py", r"^SHIFT\s*=\s*([\d.]+)")
d2_infl, d2_infl_at = src("drone/d2.py", r"own_astar_inflate_0\.33\": dict\(inflate=([\d.]+)")
arr_m, arr_at = src("drone/d2.py", r"dist_goal < ([\d.]+)\)")
arr_v, _ = src("drone/d2.py", r"spd < ([\d.]+)\)")
e6_r = [float(x) for x in re.findall(r"[\d.]+", src("sim/e6_path.py", r"for r in \(([\d., ]+)\)", cast=str)[0])]
e6_r_at = src("sim/e6_path.py", r"for r in \(([\d., ]+)\)", cast=str)[1]
d0_infl, d0_infl_at = src("drone/d0.py", r"inflate[=\s]*([\d.]+)") if os.path.exists("drone/d0.py") else (0.25, "drone/d0.py")
e1 = jload("results/e1/summary.json")
e1_band = (min(r["fc_GHz"] for r in e1["results"]), max(r["fc_GHz"] for r in e1["results"])) if e1 else (1, 5)
e6 = jload("results/e6/path.json") or {}
e6_len = sorted({v.get("length_m") for v in e6.get("variants", {}).values() if v.get("length_m")} | {e6.get("length_m")})
d2 = jload("results/drone/d2.json") or {"cases": {}}
d2_gap = {(k.split("__")[0], int(float(re.search(r"doors_(\d+)mps", k).group(1)))): round(100 * r["min_gap_flown_m"], 1)
          for k, r in d2["cases"].items()}
people = jload("results/people/people.json") or {}
p_err = sorted({r["error_m"] for r in people.values() if isinstance(r, dict) and "error_m" in r})
e5s = [jload(p) for p in ("results/e5/e5.json", "results/e5/long/e5.json", "results/e5/noise_free/e5.json") if jload(p)]
e5_means = {round(d[k]) for d in e5s for k in ("mean_error_before_cm", "mean_error_after_cm")}
e5_loss = {round(d[k], 4) for d in e5s for k in ("loss_before", "loss_after")}
e5_trials = {d["moves_tested"] for d in e5s} | {round(d["seconds"]) for d in e5s}
e5_off = {round(v) for d in e5s for v in d["error_after_cm"].values()}
e4_pct = set()
for p in glob.glob("results/e4/**/*.json", recursive=True):
    d = jload(p)
    e4_pct |= {round(100 * x) for x in walk(d, "missed") + walk(d, "ghost")}

def shares(pattern):
    out = []
    for p in glob.glob(pattern, recursive=True):
        d = jload(p)
        out += [100 * x for x in walk(d, "missed") + walk(d, "ghost")]
    return out


SHARES = {"e7": shares("results/e7/*.json"), "e8": shares("results/e8/*.json"), "e9": shares("results/e9/*.json")}
near = lambda c, vals: any(abs(c - v) <= 0.5 + 1e-9 for v in vals)

SIONNA = {"e3", "e4", "e5", "e6", "e7", "e8", "e9", "e10", "people", "spec"}
DRONE = {"d0", "d1", "d2", "d3", "drone"}
f0g, f1g = f0 / 1e9, f1 / 1e9

# rule: (name, regex, contexts or None for all, check(match) -> None if fine, else 'expected ... (file:line)')
RULES = [
    ("band GHz", NUM + DASH + NUM + r"\s*GHz", SIONNA,
     lambda m: None if (float(m[1]), float(m[2])) == (f0g, f1g) else f"generator band {f0g:g} to {f1g:g} GHz ({f0_at})"),
    ("band GHz (E1)", NUM + DASH + NUM + r"\s*GHz", {"e1"},
     lambda m: None if (float(m[1]), float(m[2])) == e1_band else f"E1 runs {e1_band[0]} to {e1_band[1]} GHz (results/e1/summary.json)"),
    ("E2 frequency", r"(?:at|,)\s*" + NUM + r"\s*GHz", {"e2"},
     lambda m: None if float(m[1]) == fc_e2 / 1e9 else f"E2 runs at {fc_e2 / 1e9:g} GHz ({fc_e2_at})"),
    ("frequency steps", r"(\d+)\s*steps", SIONNA,
     lambda m: None if int(m[1]) == nf else f"{nf} steps ({f0_at})"),
    ("drone radius", NUM + r"\s*cm(?:\s|\\n)*radius|radius(?:\s|\\n)*(?:of\s*)?" + NUM + r"\s*cm", None,
     lambda m: None if float(m[1] or m[2]) in {100 * r for r, _ in radii} else f"radius {', '.join(f'{100 * r:g}' for r, _ in radii)} cm ({rad_at})"),
    ("drone size", NUM + r"\s*cm\s*(?:drone|vehicle)\b(?!\s*radius)|(?:drone|vehicle)(?:\s*body)?\s*\(\s*" + NUM + r"\s*cm(?![\s\\n]*radius)", None,
     lambda m: None if float(m[1] or m[2]) in {100 * r for r, _ in radii} | {200 * r for r, _ in radii}
     else f"radius {', '.join(f'{100 * r:g}' for r, _ in radii)} cm, diameter {', '.join(f'{200 * r:g}' for r, _ in radii)} cm ({rad_at})"),
    ("drone diameter", NUM + r"\s*cm\s*(?:diameter|wide|across)", DRONE,
     lambda m: None if float(m[1]) in {200 * r for r, _ in radii} else f"diameter {', '.join(f'{200 * r:g}' for r, _ in radii)} cm ({rad_at})"),
    ("inflation", NUM + r"\s*cm\s*(?:inflation|from walls)|inflat\w*\s*(?:of\s*)?" + NUM + r"\s*cm", DRONE | {"e6"},
     lambda m: None if round(float(m[1] or m[2])) in {round(100 * r) for r in e6_r + [d2_infl, d0_infl]}
     else f"inflations {sorted(round(100 * r) for r in e6_r + [d2_infl, d0_infl])} cm ({e6_r_at}, {d2_infl_at})"),
    ("arrival radius", r"within\s*" + NUM + r"\s*(cm|m)\s*of the goal", None,
     lambda m: None if abs(float(m[1]) * (0.01 if m[2] == "cm" else 1) - arr_m) < 1e-9 else f"{arr_m} m ({arr_at})"),
    ("outer wall", NUM + r"\s*cm\s*concrete outer", None,
     lambda m: None if float(m[1]) == 100 * ext_t else f"{100 * ext_t:g} cm ({ext_at})"),
    ("inner wall", NUM + r"\s*cm\s*brick inner", None,
     lambda m: None if float(m[1]) == 100 * int_t else f"{100 * int_t:g} cm ({ext_at})"),
    ("footprint", NUM + r"\s*m\s*(?:by|x|×)\s*" + NUM + r"\s*m\b", SIONNA,
     lambda m: None if (float(m[1]), float(m[2])) == (fp_x, fp_y) else f"{fp_x:g} m by {fp_y:g} m ({fp_at})"),
    ("antenna standoff", NUM + r"\s*m\s*outside every side", None,
     lambda m: None if float(m[1]) == standoff else f"{standoff:g} m ({standoff_at})"),
    ("wall threshold", r"[−-]" + NUM + r"\s*dB\s*rule", None,
     lambda m: None if float(m[1]) == abs(thr) else f"{thr:g} dB ({thr_at})"),
    ("extra gain", NUM + r"\s*dB\s*of\s*extra\s*gain", None,
     lambda m: None if abs(float(m[1]) - amp) < 0.5 else f"{amp} dB ({amp_at})"),
    ("people rule", NUM + r"\s*m\s*rule", {"people"},
     lambda m: None if float(m[1]) == p_rule else f"{p_rule} m ({p_rule_at})"),
    ("people error", NUM + r"\s*m\s*from\s*P\d", {"people"},
     lambda m: None if float(m[1]) in p_err else f"stored errors {p_err} m (results/people/people.json)"),
    ("breathing rate", r"true\s*" + NUM + r"\s*Hz", {"e2"},
     lambda m: None if float(m[1]) == fb else f"{fb} Hz ({fb_at})"),
    ("D3 runs", r"(\d+)\s*runs", DRONE,
     lambda m: None if int(m[1]) == n_runs else f"{n_runs} runs ({n_runs_at})"),
    ("D3 wall shift", r"moved\s*" + NUM + r"\s*cm", DRONE,
     lambda m: None if float(m[1]) == 100 * shift else f"{100 * shift:g} cm ({shift_at})"),
    ("E6 path length", r"\(" + NUM + r"\s*m\)", {"e6"},
     lambda m: None if float(m[1]) in e6_len else f"stored lengths {e6_len} m (results/e6/path.json)"),
    ("D2 gap", NUM + r"\s*cm from a wall at (\d+)\s*m/s", {"d2", "drone"},
     lambda m: None if d2_gap.get(("e6_path", int(m[2]))) == float(m[1])
     else f"{d2_gap.get(('e6_path', int(m[2])))} cm (results/drone/d2.json)"),
    ("E5 mean error", r"from\s*" + NUM + r"\s*cm\s*to\s*" + NUM + r"\s*cm", {"e5"},
     lambda m: None if {round(float(m[1])), round(float(m[2]))} <= e5_means else f"stored means {sorted(e5_means)} cm (results/e5/**/e5.json)"),
    ("E5 loss", r"loss falls from\s*" + NUM + r"\s*to\s*" + NUM, {"e5"},
     lambda m: None if {float(m[1]), float(m[2])} <= e5_loss else f"stored losses {sorted(e5_loss)} (results/e5/**/e5.json)"),
    ("E5 trials", r"\((\d+)\s*trials,\s*(\d+)\s*s\)", {"e5"},
     lambda m: None if {int(m[1]), int(m[2])} <= e5_trials else f"stored trials and seconds {sorted(e5_trials)} (results/e5/**/e5.json)"),
    ("E5 wall off", r"ends\s*" + NUM + r"\s*cm\s*off", {"e5"},
     lambda m: None if round(float(m[1])) in e5_off else f"stored errors after the fit {sorted(e5_off)} cm (results/e5/**/e5.json)"),
    ("E7 percent", NUM + r"%", {"e7"},
     lambda m: None if near(float(m[1]), SHARES["e7"]) else "no stored missed/ghost share within 0.5 points (results/e7/*.json)"),
    ("E8 percent", r"(?<![\d.])(\d+)/(\d+)(?![\d.])|" + NUM + r"%", {"e8"},
     lambda m: None if all(near(float(x), SHARES["e8"]) for x in (m[1], m[2], m[3]) if x)
     else "no stored missed/ghost share within 0.5 points (results/e8/e8.json)"),
    ("E9 percent", NUM + r"%", {"e9"},
     lambda m: None if near(float(m[1]), SHARES["e9"]) else "no stored missed/ghost share within 0.5 points (results/e9/e9.json)"),
    ("E4 percent", NUM + r"%(?=[^.;]{0,25}(?:missed|ghost))|ghosts\s*" + NUM + r"%", {"e4"},
     lambda m: None if round(float(m[1] or m[2])) in e4_pct else "no stored missed/ghost share rounds to this (results/e4/**/*.json)"),
]


def context(path, line):
    """Which experiment a line belongs to: figure name prefix in captions, script name in sim/figs."""
    if path.endswith(".md"):
        m = re.match(r"\s*-\s*([a-z0-9]+)[_.]", line)
        if m:
            return m.group(1)
        m = re.search(r"captions_([a-z0-9]+)\.md$", path)
        return m.group(1) if m else None
    b = os.path.basename(path)
    m = re.match(r"(?:fig_)?([a-z0-9]+)[_.]", b)
    return m.group(1) if m else None


def main():
    files = sorted(glob.glob("results/figures/captions*.md")) + sorted(glob.glob("sim/figs/*.py"))
    mism, count = [], {r[0]: 0 for r in RULES}
    for p in files:
        for i, line in enumerate(open(p, encoding="utf-8"), 1):
            ctx = context(p, line)
            for name, rx, ctxs, check in RULES:
                if ctxs is not None and ctx not in ctxs:
                    continue
                inside = set()                        # character positions inside {...}, nested braces too
                if p.endswith(".py"):
                    depth = 0
                    for j, ch in enumerate(line):
                        depth += ch == "{"
                        if depth > 0:
                            inside.add(j)
                        depth -= ch == "}" and depth > 0
                for m in re.finditer(rx, line):
                    if p.endswith(".py") and ("{" in line[max(0, m.start() - 2):m.end() + 2]
                                              or m.start() in inside):
                        continue                      # number built at run time by an f-string
                    count[name] += 1
                    why = check(m)
                    if why:
                        mism.append(f"MISMATCH {p}:{i} [{name}] caption says '{m.group(0).strip()}'; code: {why}")
                    elif VERBOSE:
                        print(f"ok {p}:{i} [{name}] '{m.group(0).strip()}'")
    for x in mism:
        print(x)
    print("claims checked per rule: " + ", ".join(f"{k} {v}" for k, v in count.items()))
    total = sum(count.values())
    if mism:
        print(f"CAPTIONS NOT MET: {len(mism)} mismatches in {total} claims")
        sys.exit(1)
    print(f"CAPTIONS verified: {total} claims checked, 0 mismatches")


if __name__ == "__main__":
    main()
