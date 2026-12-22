"""Heron: two checks for the screen. 1) what a silent room is worth. 2) app colours: contrast and colour blindness."""
import numpy as np
# detection share at 120 s, 32 places, simulated (docs/debate/done.txt, Owl)
d = {"standing": 73/109, "sitting": 12/107, "lying": 3/108}
d["even mix of the three"] = sum(d.values())/3
d["sitting, rhythm known, 8 receivers (calculated)"] = 0.86
print("P(person in room | nothing shown) = p(1-d)/(1-p d), no false marks")
for p in (0.3, 0.5, 0.8):
    for k, v in d.items():
        print(f"  prior {p:.2f} {k:48s} d={v:.3f} -> {p*(1-v)/(1-p*v):.3f}")

def lin(h):
    c = np.array([int(h[i:i+2], 16) for i in (0, 2, 4)]) / 255
    return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
def lum(c): return float(c @ [0.2126, 0.7152, 0.0722])
def cr(a, b, glare=0.0):
    x, y = sorted((lum(lin(a))+glare, lum(lin(b))+glare), reverse=True); return (x+0.05)/(y+0.05)
# Machado, Oliveira, Fernandes 2009, severity 1.0, linear RGB
M = {"deutan": np.array([[0.367322,0.860646,-0.227968],[0.280085,0.672501,0.047413],[-0.011820,0.042940,0.968881]]),
     "protan": np.array([[0.152286,1.052583,-0.204868],[0.114503,0.786281,0.099216],[-0.003882,-0.048116,1.051998]])}
def lab(c):
    X = np.array([[0.4124,0.3576,0.1805],[0.2126,0.7152,0.0722],[0.0193,0.1192,0.9505]]) @ np.clip(c,0,1) / [0.95047,1,1.08883]
    f = np.where(X > 0.008856, np.cbrt(X), 7.787*X+16/116)
    return np.array([116*f[1]-16, 500*(f[0]-f[1]), 200*(f[1]-f[2])])
def de(a, b, m=None):
    A, B = lin(a), lin(b)
    if m is not None: A, B = M[m] @ A, M[m] @ B
    return float(np.linalg.norm(lab(A)-lab(B)))
C = dict(person="b4481e", maybe="e0a88e", door="8a5a3c", door_unsure="b59a84", thing="b89468", upright="75685a", floor="f7eedc", unseen="e4d9c3", hatch="c0b397", paper="f6f2ea", ink="1d1b17", white="ffffff", wall="fffaf0")
print("\ncontrast ratio, indoors and with glare added as luminance 0.3 of white on both")
for a, b in [("white","person"),("hatch","unseen"),("unseen","floor"),("maybe","floor"),("person","floor"),("wall","floor"),("ink","paper")]:
    print(f"  {a:7s} on {b:7s} {cr(C[a],C[b]):5.2f}   glare {cr(C[a],C[b],0.3):5.2f}")
print("\ncolour difference Delta E76 (normal / deutan / protan)")
for a, b in [("person","door"),("person","upright"),("maybe","door_unsure"),("maybe","thing"),("unseen","floor")]:
    print(f"  {a:7s} vs {b:11s} {de(C[a],C[b]):5.1f} {de(C[a],C[b],'deutan'):5.1f} {de(C[a],C[b],'protan'):5.1f}")
