import numpy as np

def fit_subtract(Hf, He, freqs, y_gate=0.35, dmax=0.03, step=0.002, nfft=4096):
    """Per pair, fit a complex scale and a shift (round trip 2*delta) of the street-side model to the measured
    data inside the street-side time gate (apparent y < y_gate), then subtract. Interior echoes lie beyond the gate,
    so they do not steer the fit."""
    fc = freqs[len(freqs) // 2]; w = np.hanning(len(freqs)); df = freqs[1] - freqs[0]
    yb = np.arange(nfft) * 299792458.0 / (2 * nfft * df) - 3.0
    g = (yb > -2.7) & (yb < y_gate)
    Pf = np.fft.ifft(Hf * w, nfft, axis=1)[:, g]
    best = np.full(len(Hf), np.inf); out = Hf.copy()
    for d in np.arange(-dmax, dmax + 1e-12, step):
        Hd = He * np.exp(-2j * np.pi * (freqs - fc) * 2 * d / 299792458.0)
        Pe = np.fft.ifft(Hd * w, nfft, axis=1)[:, g]
        a = (np.conj(Pe) * Pf).sum(1) / np.maximum((np.abs(Pe) ** 2).sum(1), 1e-300)
        r = (np.abs(Pf - a[:, None] * Pe) ** 2).sum(1)
        k = r < best; best[k] = r[k]; out[k] = Hf[k] - a[k, None] * Hd[k]
    return out
