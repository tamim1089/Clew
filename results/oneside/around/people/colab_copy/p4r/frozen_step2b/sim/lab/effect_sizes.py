# Size of the main real-world effects, from formulas (modelled). Two-way dB relative to the echo of an inner wall 5 m behind the facade, rows over the garden wall.
import numpy as np
db=lambda x:20*np.log10(x); lam=0.3/3.2
def refl(eps,t,f=3.2e9,sig=.07):
    e=eps-1j*sig/(2*np.pi*f*8.854e-12); n=np.sqrt(e); r=(1-n)/(1+n); p=np.exp(-2j*2*np.pi*f/3e8*n*t); return abs(r*(1-p)/(1-r*r*p))
blk=13.0; R=lambda t: db(np.sqrt(np.mean([refl(3.5,t,f)**2 for f in np.linspace(1.6e9,4.8e9,81)])))
inner=-2*blk+R(.10)-db(2*8)            # mirror image: 1/(total path)
print(f"block wall echo: 0.10 m {R(.1):.1f} dB, 0.20 m {R(.2):.1f} dB")
for fb in (15,20,25,30):
    for d,n in ((14.,'house front 14 m behind'),(10.,'garden wall 10 m behind')):
        print(f"front-to-back {fb} dB, {n}: echo {(-2*fb+R(.2)-db(2*d))-inner:+.0f} dB against the inner wall")
print(f"beam (35 dB one way) in front of the same wall: {-2*(35-blk):.0f} dB; beam 50 dB: {-2*(50-blk):.0f} dB; ITU concrete 17 dB: {-2*(17-blk):.0f} dB")
print(f"damp block +5 dB one way: {-2*5:.0f} dB on every inner echo; second 0.10 m wall: {-2*6.5:.0f} dB")
for s in (.003,.005,.01,.02): print(f"position error {s*1000:.0f} mm rms along the beam: coherent loss {-4.343*(4*np.pi*s/lam)**2:.1f} dB at 3.2 GHz, {-4.343*(4*np.pi*s/(0.3/4.8))**2:.1f} dB at 4.8 GHz")
for s in (.002,.005,.01): print(f"plaster roughness {s*1000:.0f} mm rms: mirror echo {-4.343*(4*np.pi*s/lam)**2:.1f} dB at 3.2 GHz")
for ph in (5,10,20,40): print(f"phase error {ph} deg rms per channel: {-4.343*np.radians(ph)**2:.2f} dB loss, side level about {10*np.log10(np.radians(ph)**2/16):.0f} dB with 16 channels")
v=1.0
for T in (.01,.05,.2,1.0): print(f"sweep {T*1000:.0f} ms at 1 m/s: moves {v*T*100:.0f} cm in one sweep = {v*T/(lam/2):.2f} half waves")
for t in (5,10,20): print(f"cable or amplifier drift of {t} ps: {t*1e-12*3e8/2*1000:.1f} mm of depth, {360*3.2e9*t*1e-12:.0f} deg at 3.2 GHz")
for D in (2.,10.,30.): print(f"walker's own body or pole moving at {D:.0f} mm: {360*2*D/1000/lam:.0f} deg of phase")
print(f"duct 0.4 m wide metal strip 5 m in: {db(1)-R(.1):+.0f} dB over the block wall before the beam")
print(f"fan blade 0.6 m at 200 rpm: tip speed {2*np.pi*200/60*.6:.1f} m/s, Doppler up to {2*2*np.pi*200/60*.6/lam:.0f} Hz; breathing 0.25 Hz; walking person 1 m/s {2/lam:.0f} Hz")
print(f"Wi-Fi 2.4 GHz covers {83/3200*100:.1f}% and 5G 3.3-3.8 GHz {500/3200*100:.0f}% of our band")
