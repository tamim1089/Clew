"""Vectorised 6-DoF quadrotor model for Clew D1 to D3.

N vehicles are simulated at once (numpy arrays with a leading N axis), so a Monte Carlo
of hundreds of runs costs about as much as one run.

Model (MODELLED, simplified):
- rigid body, 4 motors in an X layout, thrust per motor 0..f_max with a first-order lag
  (39 ms, plan 21.1) after a pure delay (10 ms, guess);
- isotropic quadratic drag 0.5*rho*CdA*|v|*v;
- optional direct sideways force in the body x-y plane ("canted" rotors or "gas" jets) with its
  own lag, limit and, for gas, a finite impulse;
- controller: position PD with acceleration feed-forward and drag compensation (a simple
  flatness-style outer loop), geometric attitude PD (Lee et al. 2010) at the sim rate (2 kHz),
  allocation that keeps attitude torque first and gives up collective thrust when saturated.
Not modelled: rotor drag and thrust loss at speed, ground and wall effects, battery sag, sensor noise.
"""
import math
import numpy as np
import common as c

G = c.G


def hat_vee_err(Rd, R):
    """Attitude error e_R = 0.5 * vee(Rd^T R - R^T Rd), shapes (N,3,3) -> (N,3)."""
    M = np.einsum("nji,njk->nik", Rd, R) - np.einsum("nji,njk->nik", R, Rd)
    return 0.5 * np.stack([M[:, 2, 1], M[:, 0, 2], M[:, 1, 0]], -1)


def expm_so3(w, dt):
    """Rodrigues rotation for body rates w (N,3) over dt -> (N,3,3)."""
    th = np.linalg.norm(w, axis=1) * dt
    k = w / np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-12)
    K = np.zeros((len(w), 3, 3))
    K[:, 0, 1], K[:, 0, 2], K[:, 1, 2] = -k[:, 2], k[:, 1], -k[:, 0]
    K[:, 1, 0], K[:, 2, 0], K[:, 2, 1] = k[:, 2], -k[:, 1], k[:, 0]
    s, cth = np.sin(th)[:, None, None], np.cos(th)[:, None, None]
    return np.eye(3)[None] + s * K + (1 - cth) * (K @ K)


class Quad:
    def __init__(self, veh, N=1, dt=5e-4, lat=None, wp=5.0, zp=0.9, wa=18.0, za=0.9):
        """veh: dict from common.VEHICLES. lat: None or dict(kind, F_max, tau, delay, impulse,
        thrust_eff, extra_mass)."""
        self.N, self.dt = N, dt
        lat = lat or dict(kind="none", F_max=0.0, tau=0.01, delay=0.0, impulse=np.inf,
                          thrust_eff=1.0, extra_mass=0.0)
        self.lat = lat
        self.m = veh["m"] + lat["extra_mass"]
        self.J = np.array(veh["J"]) * (self.m / veh["m"])
        self.CdA = veh["CdA"]
        self.radius = veh["radius"]
        self.f_max = veh["T_max"] * lat["thrust_eff"] / 4.0
        a = veh["arm"] / math.sqrt(2)
        self.mx = np.array([a, -a, a, -a]); self.my = np.array([a, -a, -a, a])
        self.spin = np.array([1.0, 1.0, -1.0, -1.0]); self.kq = 0.016
        A = np.vstack([np.ones(4), self.my, -self.mx, self.kq * self.spin])
        self.A, self.Ainv = A, np.linalg.inv(A)
        self.kp, self.kd = wp ** 2, 2 * zp * wp
        self.KR, self.Kw = self.J * wa ** 2, self.J * 2 * za * wa
        self.nd = max(1, int(round(c.DELAY / dt)))
        self.nl = max(1, int(round(lat["delay"] / dt))) if lat["kind"] != "none" else 1
        self.reset()

    def reset(self, p=None, v=None, R=None):
        N = self.N
        self.p = np.zeros((N, 3)) if p is None else np.array(p, float).reshape(N, 3)
        self.v = np.zeros((N, 3)) if v is None else np.array(v, float).reshape(N, 3)
        self.R = np.tile(np.eye(3), (N, 1, 1)) if R is None else np.array(R, float).reshape(N, 3, 3)
        self.w = np.zeros((N, 3))
        f0 = self.m * G / 4.0 * np.ones((N, 4))
        if v is not None:   # trim thrust for the starting speed
            spd = np.linalg.norm(self.v, axis=1)
            D = 0.5 * c.RHO * self.CdA * spd ** 2
            f0 = (np.sqrt((self.m * G) ** 2 + D ** 2) / 4.0)[:, None] * np.ones((1, 4))
        self.f = f0.copy()
        self.fbuf = np.repeat(f0[None], self.nd, 0)
        self.ulat = np.zeros((N, 2)); self.ubuf = np.zeros((self.nl, N, 2))
        self.imp = np.zeros(N)
        self.k = 0

    @staticmethod
    def trim_R(vel, m, CdA):
        """Attitude that holds level flight at velocity vel (N,3) with zero yaw."""
        vel = np.atleast_2d(vel)
        spd = np.linalg.norm(vel, axis=1, keepdims=True)
        F = m * G * np.array([[0, 0, 1.0]]) + 0.5 * c.RHO * CdA * spd * vel
        return Quad.R_from_b3(F / np.linalg.norm(F, axis=1, keepdims=True))

    @staticmethod
    def R_from_b3(b3):
        b1c = np.array([[1.0, 0, 0]])
        b2 = np.cross(b3, b1c); b2 /= np.maximum(np.linalg.norm(b2, axis=1, keepdims=True), 1e-9)
        b1 = np.cross(b2, b3)
        return np.stack([b1, b2, b3], -1)

    def step(self, pr, vr, ar, gas_on=None):
        """One control + physics step. pr, vr, ar: (N,3) reference. gas_on: (N,) bool."""
        N, dt, m = self.N, self.dt, self.m
        spd = np.linalg.norm(self.v, axis=1, keepdims=True)
        Fd = 0.5 * c.RHO * self.CdA * spd * self.v                    # drag force magnitude dir +v
        acmd = ar - self.kp * (self.p - pr) - self.kd * (self.v - vr)
        Fdes = m * (acmd + np.array([0, 0, G])) + Fd
        b3 = self.R[:, :, 2]
        # direct sideways force: cover the part of Fdes the current thrust axis cannot give
        if self.lat["kind"] != "none":
            Fperp = Fdes - b3 * np.sum(b3 * Fdes, 1, keepdims=True)
            ub = np.einsum("nji,nj->ni", self.R, Fperp)[:, :2]
            mag = np.linalg.norm(ub, axis=1, keepdims=True)
            ub = ub * np.minimum(1.0, self.lat["F_max"] / np.maximum(mag, 1e-9))
            if self.lat["kind"] == "gas":
                ok = (self.imp < self.lat["impulse"])
                if gas_on is not None:
                    ok &= gas_on
                ub = ub * ok[:, None]
            self.ubuf[self.k % self.nl] = ub
            ucmd = self.ubuf[(self.k + 1) % self.nl]
            self.ulat += (ucmd - self.ulat) * min(1.0, dt / self.lat["tau"])
            Flat = np.einsum("nij,nj->ni", self.R[:, :, :2], self.ulat)
            self.imp += np.linalg.norm(self.ulat, axis=1) * dt
        else:
            Flat = np.zeros((N, 3))
        Frot = Fdes - Flat
        # the thrust axis aims at the FULL demand; the side force only fills the gap while the axis turns.
        # (Aiming at Fdes - Flat froze the tilt while gas was on, and the drone swung when the gas stopped:
        # first D3 run, gas touched walls in 98% of runs.) Keep the axis within 80 degrees of vertical.
        Faim = Fdes.copy()
        Faim[:, 2] = np.maximum(Faim[:, 2], 0.18 * np.linalg.norm(Faim[:, :2], axis=1))
        b3d = Faim / np.linalg.norm(Faim, axis=1, keepdims=True)
        T = np.sum(Frot * b3, 1)
        # tilt-prioritised attitude control (Brescianini and D'Andrea 2018 idea): turn the thrust
        # axis by the shortest rotation first; hold yaw separately with a low gain and capped torque,
        # so weak yaw authority never steals thrust from the tilt
        k = np.cross(b3, b3d)
        ang = np.arctan2(np.linalg.norm(k, axis=1), np.sum(b3 * b3d, 1))
        e_w = k / np.maximum(np.linalg.norm(k, axis=1, keepdims=True), 1e-9) * ang[:, None]
        e_b = np.einsum("nji,nj->ni", self.R, e_w)                       # into body frame
        tau = self.KR * e_b - self.Kw * self.w + np.cross(self.w, self.J * self.w)
        # yaw: rate damping only (a heading loop on Euler yaw fights the tilt; flights here last seconds)
        tau[:, 2] = -self.J[2] * 12.0 * self.w[:, 2]
        # allocation, attitude first
        ft = tau @ self.Ainv[:, 1:].T                                    # (N,4) torque part
        lo, hi = -ft.min(1), self.f_max - ft.max(1)
        spread = ft.max(1) - ft.min(1)
        sc = np.where(spread > self.f_max, self.f_max / np.maximum(spread, 1e-9), 1.0)
        ft *= sc[:, None]; lo, hi = -ft.min(1), self.f_max - ft.max(1)
        base = np.clip(T / 4.0, lo, np.maximum(lo, hi))
        fcmd = np.clip(base[:, None] + ft, 0.0, self.f_max)
        # motors: pure delay then first-order lag
        self.fbuf[self.k % self.nd] = fcmd
        fdel = self.fbuf[(self.k + 1) % self.nd]
        self.f += (fdel - self.f) * (dt / c.TAU_MOTOR)
        # rigid body
        Tsum = self.f.sum(1)
        tq = np.stack([self.f @ self.my, -(self.f @ self.mx), self.kq * (self.f @ self.spin)], -1)
        acc = (self.R[:, :, 2] * Tsum[:, None] + Flat - Fd) / m - np.array([0, 0, G])
        wdot = (tq - np.cross(self.w, self.J * self.w)) / self.J
        self.v += acc * dt; self.p += self.v * dt
        self.w += wdot * dt; self.R = self.R @ expm_so3(self.w, dt)
        self.k += 1
        return acc


def line_reference(s_t, v_t, a_t, p0, u):
    """Straight-line reference along unit vector u from p0, given s(t), v(t), a(t)."""
    u = np.asarray(u, float)
    return (p0[None] + s_t[:, None] * u[None], v_t[:, None] * u[None], a_t[:, None] * u[None])


def path_reference(t, s_t, v_t, a_t, s, xy, kap, z):
    """Reference along a dense 2D path at height z: position, velocity, acceleration (K,3)."""
    x = np.interp(s_t, s, xy[:, 0]); y = np.interp(s_t, s, xy[:, 1])
    tx = np.gradient(xy[:, 0], s); ty = np.gradient(xy[:, 1], s)
    nrm = np.hypot(tx, ty); tx, ty = tx / nrm, ty / nrm
    Tx = np.interp(s_t, s, tx); Ty = np.interp(s_t, s, ty)
    # signed curvature from heading change
    hd = np.unwrap(np.arctan2(ty, tx)); ks = np.gradient(hd, s)
    K = np.interp(s_t, s, ks)
    P = np.c_[x, y, np.full_like(x, z)]
    V = np.c_[Tx * v_t, Ty * v_t, np.zeros_like(x)]
    A = np.c_[Tx * a_t - Ty * K * v_t ** 2, Ty * a_t + Tx * K * v_t ** 2, np.zeros_like(x)]
    return P, V, A


class PathFollower:
    """Path following instead of clock tracking (the contouring idea behind MPCC, plan 21.7).

    Each step the reference point is the path point nearest to the vehicle, so along-track
    error cannot build up. Reference speed comes from the speed profile at that point; the
    turning acceleration is taken a short look-ahead further on, so the body starts to bank
    before a corner. Works for N vehicles at once.
    """

    def __init__(self, s, xy, vprof, z, look=0.08, look_v=0.15):
        self.s, self.xy, self.vp, self.z, self.look, self.look_v = s, xy, vprof, z, look, look_v
        tg = np.c_[np.gradient(xy[:, 0], s), np.gradient(xy[:, 1], s)]
        self.tg = tg / np.linalg.norm(tg, axis=1, keepdims=True)
        hd = np.unwrap(np.arctan2(self.tg[:, 1], self.tg[:, 0]))
        self.kap = np.gradient(hd, s)
        self.dvds = np.gradient(vprof, s)
        self.ds = float(np.median(np.diff(s)))

    def project(self, p, sig_prev, back=0.3, fwd=1.5):
        """Nearest arc length to points p (N,2), searched near sig_prev."""
        offs = np.arange(-back, fwd, self.ds)
        cand = np.clip(sig_prev[:, None] + offs[None], 0, self.s[-1])            # (N,M)
        cx = np.interp(cand, self.s, self.xy[:, 0]); cy = np.interp(cand, self.s, self.xy[:, 1])
        d2 = (cx - p[:, :1]) ** 2 + (cy - p[:, 1:2]) ** 2
        return cand[np.arange(len(p)), np.argmin(d2, 1)]

    def reference(self, p, v, sig, vcap=None):
        """Reference P, V, A (N,3) for vehicles at p with speed v, at arc length sig.
        vcap: optional (N,) speed cap from a governor."""
        s = self.s
        P = np.c_[np.interp(sig, s, self.xy[:, 0]), np.interp(sig, s, self.xy[:, 1]), np.full(len(sig), self.z)]
        tx = np.interp(sig, s, self.tg[:, 0]); ty = np.interp(sig, s, self.tg[:, 1])
        # speed preview: plan speed and acceleration read look_v seconds ahead, so braking starts
        # before the force has finished swinging (about 150 ms on this model)
        spd0 = np.linalg.norm(v[:, :2], axis=1)
        sig_v = np.minimum(sig + spd0 * self.look_v, s[-1])
        vr = np.interp(sig_v, s, self.vp)
        # feed-forward dv/dt = dv/ds * ds/dt with the vehicle's own speed: a stalled vehicle gets no
        # braking feed-forward (using the planned speed here deadlocked the follower before a speed dip)
        ar = spd0 * np.interp(sig_v, s, self.dvds)
        if vcap is not None:
            capped = vr > vcap
            vr = np.where(capped, vcap, vr); ar = np.where(capped, 0.0, ar)
        spd = np.maximum(np.linalg.norm(v[:, :2], axis=1), vr)
        sig_la = np.minimum(sig + spd * self.look, s[-1])
        k_la = np.interp(sig_la, s, self.kap)
        txl = np.interp(sig_la, s, self.tg[:, 0]); tyl = np.interp(sig_la, s, self.tg[:, 1])
        V = np.c_[tx * vr, ty * vr, np.zeros(len(sig))]
        # centripetal feed-forward with the larger of actual and planned speed: a vehicle that enters
        # a corner too fast still gets the sideways push it needs
        A = np.c_[tx * ar - tyl * k_la * spd ** 2, ty * ar + txl * k_la * spd ** 2, np.zeros(len(sig))]
        return P, V, A
