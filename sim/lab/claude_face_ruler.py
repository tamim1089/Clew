"""Claude: the house face's own echo as a ruler from 20 m. Aimed G502 scans, frozen far rule (crane_far_v4). Simulated, one house, truth only scores.
1. How exact is it: every stop gets a random 100 mm rms error towards the house, receiver noise of a 1 microwatt radio is added, and the ruler's reading is compared with the error that was put in.
2. A drift that grows evenly to 0.5 m towards the house over the whole walk, with and without the ruler. Pass mark for 'aligned', written before the first run: shown at least 0.9 of the unshaken scan's, wrong at most 0.05 more, both sides.
  python sim/lab/claude_face_ruler.py <west|front>"""
import sys; sys.argv = [sys.argv[0], sys.argv[1], "0"]
exec(open("sim/lab/claude_depth_shake.py").read().split("if len(sys.argv) > 3:")[0].split('"""', 2)[2])
import inspect; src = inspect.getsource(aligned) if False else open("sim/lab/claude_depth_shake.py").read(); i = src.index("def aligned"); body = src[i:src.index("def run")].replace("return G * np.exp(-1j * np.angle(s))[:, None], np.std(o)", "return G * np.exp(-1j * np.angle(s))[:, None], (o - mid, np.angle(s))"); assert "(o - mid" in body
exec(body.replace("def aligned", "def ruler"))
KT = 1.380649e-23 * 290; t_tone = (128 / 8 / 1.2) / (len(tx) / (np.ptp(tx[:, 0]) + .4)) / len(f); sigma = np.sqrt(KT * 10**.6 / (t_tone * 1e-6 * 10**.6)); g = np.random.default_rng(7)
noise = lambda: (g.standard_normal(H.shape) + 1j * g.standard_normal(H.shape)) * sigma / np.sqrt(2)
_, stop = np.unique(tx[:, 0].round(3), return_inverse=True); stop = stop.ravel(); e = g.normal(0, .1, stop.max() + 1)[stop]
near = np.abs(rx[:, 0] - tx[:, 0]) < .15
still = ruler(H)[1][0]; got = ruler(H * np.exp(-4j * np.pi * f * e[:, None] / C0) + noise())[1][0]; d = (got - still) / 2 - e; d -= np.median(d)
print(f"{side:5s} ruler error, one shot: middle {1e3 * np.median(np.abs(d)):.2f} mm, 95 of 100 shots within {1e3 * np.percentile(np.abs(d), 95):.2f} mm, worst {1e3 * np.abs(d).max():.1f} mm ({len(d)} shots, 100 mm errors put in, noise of 1 microwatt)", flush=True)
w = 2 * .5 * (tx[:, 0] - tx[:, 0].min()) / np.ptp(tx[:, 0]); S = H * np.exp(-2j * np.pi * f * (w - w.mean())[:, None] / C0) + noise()
run(S, "drift 0.5 m, raw"); run(aligned(S)[0], "drift 0.5 m, aligned")
