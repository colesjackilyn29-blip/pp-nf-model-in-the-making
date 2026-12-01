#!/usr/bin/env python3
"""
PP–NF Micro-to-Macro Closure + Lightweight Universe Simulation
Zenodo package script 03
"""
import math, time, json
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "results"
OUT.mkdir(exist_ok=True)

W_SAT = 2.5e33                  # Pa (nuclear scale, frozen)
MEV_FM3_TO_PA = 1.60217662e32
R_MU, R_E = 0.841, 0.877        # fm
GAMMA = (R_E / R_MU)**3
A_SWING = 1.0 - (R_MU / R_E)**3

def shoulder(r, r_core=0.5, r_surf=1.2, w_sat=W_SAT, w_amb=1e-10):
    r = np.asarray(r, float)
    w = np.empty_like(r)
    w[r <= r_core] = w_sat
    w[r >= r_surf] = w_amb
    m = (r > r_core) & (r < r_surf)
    x = (r[m] - r_core) / (r_surf - r_core)
    w[m] = w_amb + (w_sat - w_amb) * 0.5 * (1 + np.cos(np.pi * x))
    return w

def interface_P(n, w_sat=W_SAT):
    return w_sat * n**(1.0/3.0)

def global_swing(t, fmin=6.25e-46, T=80.0):
    phase = 0.5 * (1 - np.cos(2 * np.pi * t / T))
    logf = np.log10(fmin) + (np.log10(0.5) - np.log10(fmin)) * (phase**2) * (A_SWING / 0.35)
    return 10**logf

class Universe2D:
    def __init__(self, N=1200, M=64, L=100.0, seed=7):
        rng = np.random.default_rng(seed)
        self.N, self.M, self.L, self.dx = N, M, L, L/M
        self.pos = rng.uniform(0, L, (N, 2))
        self.vel = rng.normal(0, 0.15, (N, 2))
        self.n = np.ones(N)
        self.act = np.ones(N, bool)
        kx = 2*np.pi*np.fft.fftfreq(M, d=self.dx)
        ky = 2*np.pi*np.fft.fftfreq(M, d=self.dx)
        KX, KY = np.meshgrid(kx, ky, indexing="ij")
        K2 = KX**2 + KY**2
        K2[0, 0] = 1.0
        self.G = -1.0 / (K2 + (2*np.pi/(0.35*L))**2)
        self.G[0, 0] = 0.0

    def step(self, dt=0.25, coup=4.5, damp=0.992):
        src = np.zeros((self.M, self.M))
        p, n = self.pos[self.act], self.n[self.act]
        wgt = n**(2.0/3.0)
        ix = np.floor(p[:, 0]/self.dx).astype(int) % self.M
        iy = np.floor(p[:, 1]/self.dx).astype(int) % self.M
        np.add.at(src, (ix, iy), wgt)
        wk = np.fft.fft2(src) * self.G
        w = np.real(np.fft.ifft2(wk))
        gx = (np.roll(w, -1, 0) - np.roll(w, 1, 0)) / (2*self.dx)
        gy = (np.roll(w, -1, 1) - np.roll(w, 1, 1)) / (2*self.dx)
        ax = coup * (-gx[ix, iy])
        ay = coup * (-gy[ix, iy])
        self.vel[self.act] = self.vel[self.act]*damp + np.c_[ax, ay]*dt
        self.pos[self.act] = (self.pos[self.act] + self.vel[self.act]*dt) % self.L
        # coalescence
        for i in np.where(self.act)[0]:
            if not self.act[i]: continue
            for j in np.where(self.act)[0]:
                if j <= i or not self.act[j]: continue
                d = self.pos[j] - self.pos[i]
                d -= self.L * np.round(d / self.L)
                if np.dot(d, d) < 1.2**2:
                    n1, n2 = self.n[i], self.n[j]
                    nt = n1 + n2
                    self.pos[i] = (n1*self.pos[i] + n2*self.pos[j]) / nt % self.L
                    self.vel[i] = (n1*self.vel[i] + n2*self.vel[j]) / nt
                    self.n[i] = nt
                    self.act[j] = False
        return w

# Run
t0 = time.perf_counter()
r = np.linspace(0, 2.5, 300)
wsh = shoulder(r)
t = np.linspace(0, 160, 300)
fpp = global_swing(t)
sim = Universe2D()
hist = []
for _ in range(150):
    wfield = sim.step()
    nact = sim.n[sim.act]
    hist.append(np.sum(nact**(2./3.)) / np.sum(nact))
elapsed = (time.perf_counter() - t0) * 1000
nact = sim.n[sim.act]

report = {
    "w_sat_Pa": W_SAT,
    "w_sat_MeV_fm3": W_SAT / MEV_FM3_TO_PA,
    "inertia_ratio_gamma": float(GAMMA),
    "swing_amplitude": float(A_SWING),
    "P_PP_Fe56_Pa": float(interface_P(56)),
    "runtime_ms": elapsed,
    "final_clusters": int(len(nact)),
    "largest_n": int(np.max(nact)) if len(nact) else 0,
    "final_surface_ratio": float(hist[-1])
}
json.dump(report, open(OUT / "03_universe_report.json", "w"), indent=2)
print(json.dumps(report, indent=2))

fig, ax = plt.subplots(1, 3, figsize=(13, 3.8), constrained_layout=True)
ax[0].semilogy(r, wsh)
ax[0].set_title("Core–surface shoulder")
ax[0].set_xlabel("r (fm)")
ax[1].semilogy(t, fpp)
ax[1].set_title("Global volume swing")
ax[1].set_xlabel("t (Gyr)")
ax[2].plot(hist)
ax[2].set_title("Surface reduction")
ax[2].set_ylim(0, 1.05)
fig.savefig(OUT / "03_universe_diagnostics.png", dpi=150)
plt.close(fig)
print(f"✓ Universe diagnostics written to {OUT}/")
