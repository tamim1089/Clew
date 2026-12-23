"""Raven: name the paths behind the echo 1.2 m behind the face (G902, G903, back). Card only; on the laptop WHO_DRY=1 builds the scene and stops.
  python3 -u sim/lab/raven_who.py G903 [none|short_bounces|joints|rim_pairs|hollow_rims]
Scene and settings are the stored scan's (claude_far_card.py / neon_hood_test.trace_hood_side, unchanged), 2 stops, 2 rows, one sender and one receiver.
"joints" off needs hollow_rims off too (it asserts joints). Simulated."""
import os, sys, time, atexit, shutil, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
villa = sys.argv[1]; OFF = sys.argv[2] if len(sys.argv) > 2 else "none"; DRY = os.environ.get("WHO_DRY") == "1"
ROWS = dict(G902=(3.33, 3.83), G903=(3.43, 3.93))[villa]; STOPS = ((5.0, 5.1, 4.925), (10.0, 9.9, 10.125))     # stop, sender x, receiver x, as in the stored back files
assert OFF in ("none", "short_bounces", "joints", "rim_pairs", "hollow_rims")
os.environ["SCENE_DIR"] = tempfile.mkdtemp(prefix="clew_who_"); atexit.register(shutil.rmtree, os.environ["SCENE_DIR"], True)
os.environ.update(AIM="0.9", EVEN="0.8,0.5", UNION="2", SEED="42", ROWS=",".join(map(str, ROWS))); os.environ.setdefault("HB_WAVES", "10")
C0 = 299792458.0; KIND = {1: "mirror", 2: "diffuse", 4: "through", 8: "edge"}

def who(K, A, V, xml, objs, side, dist):
    off = dict(short_bounces=dict(SHORT_BOUNCES="0"), joints=dict(JOINTS="0", HOLLOW_RIMS="0", EDGE_TONES="0"), rim_pairs=dict(RIM_PAIRS="0"), hollow_rims=dict(HOLLOW_RIMS="0", EDGE_TONES="0")).get(OFF, {})
    os.environ.update(off, MAX_PATHS="1500000"); K.MAX_PATHS = 1500000
    if DRY:
        for x, xt, xr in STOPS: print("stop", x, "sender", A.to_house(side, [(xt, -dist, ROWS[0])])[0].round(2), "receiver", A.to_house(side, [(xr, -dist, ROWS[0])])[0].round(2))
        print(f"scene ok: {len(objs)} objects, house depth {A.DEPTH}, man {dist:.2f} m from the face, off: {OFF}"); return
    K.edge_tones_on(); import hollow; base = hollow.sums; got = []
    def tap(*k): got.append(k); return base(*k)
    hollow.sums = tap
    for x, xt, xr in STOPS:
        for z in ROWS:
            t, r = A.to_house(side, [(xt, -dist, z)]), A.to_house(side, [(xr, -dist, z)]); got.clear(); t0 = time.time()
            K.run_split(xml, objs, [(*t[0], "p")], [(*r[0], "p")], 8, 8000000)
            F = K.FREQS; wrap = C0 / 2 / (F[1] - F[0]); N = 16384; win = np.hanning(len(F)); D = np.arange(-1., 4.0, .02)
            def prof(h): p = np.abs(np.fft.ifft(np.asarray(h) * win, N)) ** 2; return p[np.round(((dist + D) % wrap) / wrap * N).astype(int) % N]
            tot = prof(K.H_HOLLOW[0, 0]); face = tot[np.abs(D) < .4].max(); db = lambda p: 10 * np.log10(p / face + 1e-30); at = (D > 1.0) & (D < 1.4)
            print(f"\n== {villa} {side} stop {x} m, row {z} m, off={OFF}: whole echo at 1.0 to 1.4 m behind the face {db(tot[at].max()):.1f} dB at {D[at][tot[at].argmax()]:.2f} m ({time.time() - t0:.0f} s)", flush=True)
            if OFF != "none": continue
            W_, sc, ob, xm, n, a, tau, inter, objects, verts, start = got[-1]
            names = {int(sc.get(k).object_id): k for k in ob}; geo = C0 * np.real(tau) / 2 - dist; c = np.flatnonzero((geo > .4) & (geo < 2.2)); c = c[np.argsort(-np.abs(a[c]).max(1))][:150]; rows = []
            for i in c:
                if "hollow_rims" in sys.modules: sys.modules["hollow_rims"]._S["geo_key"] = None      # its cache would hand one path the shape of the last
                s = slice(i, i + 1); _, h = base(W_, sc, ob, xm, np.zeros(1, int), a[s], tau[s], inter[:, s], objects[:, s], verts[:, s], start[s]); p = prof(h[0, 0]); j = int(p.argmax())
                if .9 <= D[j] <= 1.7: rows.append((float(db(p[j])), float(D[j]), int(i)))
            print(f"   {len(c)} strongest of {int(((geo > .4) & (geo < 2.2)).sum())} paths near that delay looked at; {len(rows)} peak 0.9 to 1.7 m behind the face")
            for level, depth, i in sorted(rows, reverse=True)[:15]:
                k = [d for d in range(inter.shape[0]) if inter[d, i] > 0]; P = [verts[d, i] for d in k]; short = any(np.linalg.norm(q - p) < .01 for p, q in zip(P, P[1:]))
                made = ["kept by short_bounces" if short else "tracer"] + (["edge: joints, rim_pairs, hollow_rims can act"] if any(inter[d, i] == 8 for d in k) else [])
                print(f"   {level:6.1f} dB  {depth:.2f} m | {' > '.join(KIND.get(int(inter[d, i]), str(int(inter[d, i]))) for d in k)} | {' > '.join(names.get(int(objects[d, i]), '?') for d in k)} | "
                      + " ".join("(%.2f, %.2f, %.2f)" % tuple(float(v) for v in p) for p in P) + " | " + "; ".join(made), flush=True)
    hollow.sums = base

sys.argv = [sys.argv[0], villa, "back", "20", "far20_pole_back10"]; src = open(os.path.join(HERE, "claude_far_card.py")).read(); a = "s = s.split('if __name__ == \"__main__\":')[0]"; assert src.count(a) == 1
more = '''put('    os.environ["VILLA"] = villa\\n\\n    H_list', '    os.environ["VILLA"] = villa\\n    return who(K, A, V, xml, objs, side, float(dist_m))\\n\\n    H_list')
'''
src = src.replace(a, more + a); b = 'g = dict(__name__="far",'; assert src.count(b) == 1; src = src.replace(b, 'g = dict(__name__="far", who=who,')
exec(compile(src, "claude_far_card_who", "exec"), dict(__name__="card", __file__=os.path.join(HERE, "claude_far_card.py"), who=who))
