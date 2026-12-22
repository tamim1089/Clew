import sys, numpy as np, torch, time
exec(open("sim/lab/wolf_two.py").read().split("def low_image")[0].replace('cmd = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 0', 'cmd="t"; N=0'))
import people_v4_run as R4
torch.set_num_threads(1); H = WB.Lab("G501", 0, 32); T0 = time.time()
rng = np.random.default_rng(5); sp = 3; add_spots(H, sp, [(0., 0., 0.)])
b = H.make(rng, False); b.update(post="standing", db=-8., rms=(1., .7))
a = R4.SimM.echo(H, 0, b, 0, [], np.random.default_rng(1)); c = H.echo(0, b, 0, [], np.random.default_rng(1)); z = H.echo(0, b, 1, [], np.random.default_rng(1))
print("mine against the runs' echo, relative difference", float((a - c).norm() / a.norm()), "| zero shift copy", float((z - c).norm() / c.norm()))
tot = 0
for i in range(32):
    e = H.echo(i, b, 0, [], np.random.default_rng([1, i])); im = H.image(e[:], i) if False else None
    U, sv, Vh = torch.linalg.svd(e.reshape(H.K, -1), full_matrices=False); r = max(1, min(10, int((sv > 3e-3 * sv[0]).sum()))); ce = torch.einsum("kr,rhv->khv", U[:, :r], H.image((sv[:r, None] * Vh[:r]).reshape(r, 32, len(F)), i))
    q = float(((ce[:, 0][:, torch.tensor(np.hypot(*(H.v - H.P[0]).T) < .5)].abs() ** 2).sum(0) / H.mu[i]).max()); tot += q
    if time.time() - T0 > 55: break
print("spot", sp, "standing -8 dBsm: body echo over", i + 1, "places", round(tot, 1), "mu", H.mu[:4].tolist())
