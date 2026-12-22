# Lynx: can the wall echo, fitted every frame, remove the radio's common flicker? Calculated, toy paths, 2400-2483.5 MHz.
# H(f,t) = leak + wall + still clutter + person(t); radio gain g(t)=(1+a)(e^{j phi}) common to all paths.
import numpy as np
rng = np.random.default_rng(1)
f = np.linspace(2.402e9, 2.481e9, 40); c = 3e8
fs = 4.0; N = 480; t = np.arange(N)/fs
def path(d): return np.exp(-2j*np.pi*f*2*d/c)
leak = 10**(-30/20)*path(0.08); wall = 10**(-54/20)*path(1.0); back = 10**(-70/20)*path(4.6)
static = leak + wall + back
def flicker(level_dbc):           # phase noise, 1/f, level_dbc at 1 Hz (rad^2/Hz, one sided)
    fr = np.fft.rfftfreq(N, 1/fs); S = np.zeros_like(fr); S[1:] = 10**(level_dbc/10)/fr[1:]
    z = (rng.standard_normal(len(fr)) + 1j*rng.standard_normal(len(fr)))*np.sqrt(S*fs*N/4)
    return np.fft.irfft(z, N)
def band(x):                      # keep 0.15 to 0.6 Hz (breathing)
    X = np.fft.fft(x, axis=0); fr = np.abs(np.fft.fftfreq(N, 1/fs)); X[(fr < 0.15) | (fr > 0.6)] = 0
    return np.fft.ifft(X, axis=0)
def clean(H, K):                  # per frame: fit complex gain (K=1) or gain+delay slope (K=2) against the mean echo
    H0 = H.mean(0); B = [H0]
    if K >= 2: B.append(H0*(f - f.mean())/(f.max()-f.min()))
    if K >= 3: B += [wall*(f - f.mean())/(f.max()-f.min()), leak]
    B = np.array(B).T; Q, _ = np.linalg.qr(B)
    return (H - H0) - (H - H0) @ Q.conj() @ Q.T
def rms(x): return np.sqrt(np.mean(np.abs(x)**2))
def run(dper, K, common=True, slope=0.0, sway=0.0, theta=0.0):
    out = []
    for trial in range(20):
        br = 0.004*np.sin(2*np.pi*0.28*t + rng.uniform(0, 6.28))     # 4 mm chest
        sw = sway*band(rng.standard_normal(N)).real/rms(band(rng.standard_normal(N)).real) if sway else 0*t
        phi = flicker(-100); a = flicker(-100); phi2 = flicker(-100)
        g = 1 + a[:, None] + 1j*phi[:, None] + 1j*slope*phi2[:, None]*((f-f.mean())/(f.max()-f.min()))[None, :]
        pa = 10**(-90/20)     # person echo
        P = pa*np.exp(-2j*np.pi*f*2*(dper + br[:, None] - sw[:, None]*np.cos(theta))/c)
        W = wall*np.exp(4j*np.pi*f*sw[:, None]/c); B_ = back*np.exp(4j*np.pi*f*sw[:, None]/c)
        noise = g*(leak + W + B_ + P) - (leak + W + B_ + P)          # only the radio fault
        sig = P
        clean_noise = clean((leak + W + B_) + noise, K) if K else (leak+W+B_+noise) - (leak+W+B_+noise).mean(0)
        clean_sig = clean(static + sig, K) if K else sig - sig.mean(0)
        raw_noise = noise + (W + B_ - wall - back)
        out.append((rms(band(raw_noise)), rms(band(clean_noise)), rms(band(sig-sig.mean(0))), rms(band(clean_sig))))
    m = np.mean(out, 0)
    return 20*np.log10(m[0]/m[1]), 20*np.log10(m[3]/m[2])
for d in (2.0, 3.0, 5.0):
    print(f"person at {d} m")
    for label, kw in [("common gain noise only", {}), ("noise with 10 % tilt across the band", {"slope": 0.1}),
                      ("antenna sway 0.1 mm, person 30 deg off", {"sway": 1e-4, "theta": np.pi/6}),
                      ("antenna sway 1 mm, person 30 deg off", {"sway": 1e-3, "theta": np.pi/6})]:
        for K in (1, 2, 3):
            r, s = run(d, K, **kw)
            print(f"  {label:42s} K={K}: fault removed {r:6.1f} dB, person kept {s:6.1f} dB")

# many still reflectors seen at different angles: sway is then not one common factor
print("with 20 still reflectors (2 to 8 m, -65 to -85 dB, angles up to 60 deg), sway 0.1 mm")
for K in (1, 2, 3):
    res = []
    for trial in range(20):
        ds = rng.uniform(2, 8, 20); th = rng.uniform(0, np.pi/3, 20); am = 10**(-rng.uniform(65, 85, 20)/20)
        x = band(rng.standard_normal(N)).real; sw = 1e-4*x/rms(x)
        M = wall*np.exp(4j*np.pi*f*sw[:, None]/c) + leak
        for d_, th_, a_ in zip(ds, th, am): M = M + a_*path(d_)*np.exp(4j*np.pi*f*np.cos(th_)*sw[:, None]/c)
        br = 0.004*np.sin(2*np.pi*0.28*t); P = 10**(-90/20)*np.exp(-4j*np.pi*f*(3.0 + br[:, None])/c)
        H0 = M.mean(0)
        raw = rms(band(M - H0)); left = rms(band(clean(M, K)))
        sig = rms(band(clean(M + P, K) - clean(M, K))); res.append((raw, left, sig))
    r, l, s = np.mean(res, 0)
    print(f"  K={K}: sway fault removed {20*np.log10(r/l):5.1f} dB; what is left vs the person echo {20*np.log10(l/s):5.1f} dB")

# receiver beside a 25 mW e.i.r.p. sender (calculated)
print("overload budget")
eirp, G = 14.0, 6.0; pc = eirp - G
for iso in (15, 25, 35, 55):
    leak_dbm = pc - iso; FS = leak_dbm + 6            # gain set so the leak sits 6 dB under full scale
    for bits in (10.5, 14):
        dens = FS - (6.02*bits + 1.76) - 10*np.log10(20e6)
        nf = 10*np.log10(10**((dens + 174)/10) + 10**(6/10))
        print(f"  isolation {iso} dB: leak {leak_dbm:5.1f} dBm, {bits} effective bits at 20 MS/s: noise figure {nf:4.1f} dB")
