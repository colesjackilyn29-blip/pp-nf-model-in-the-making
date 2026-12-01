#!/usr/bin/env python3
"""
PP–NF Strong-Force Geometric Binding Curve (Iron-Peak Module)
Zenodo package script 02
"""
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import json

OUT = Path(__file__).resolve().parent.parent / "results"
OUT.mkdir(exist_ok=True)

def energy_per_nucleon(A, Z=None):
    if Z is None:
        Z = A / (2.0 + 0.015 * A**(2.0/3.0))
    a_S, a_C, a_sym = 18.0, 0.717, 23.0
    E = (a_S * A**(-1.0/3.0)
         + a_C * Z*(Z-1) * A**(-4.0/3.0)
         + a_sym * ((A - 2*Z)/A)**2)
    delta = 12.0 * A**(-0.5)
    if A % 2 == 0 and Z % 2 == 0:
        E -= delta
    elif A % 2 == 0:
        E += delta
    return E

A_values = np.arange(4, 120)
E_A = np.array([energy_per_nucleon(a) for a in A_values])
imin = int(np.argmin(E_A))
A_min = int(A_values[imin])
E_min = float(E_A[imin])
E_Fe = float(energy_per_nucleon(56))
E_Ni = float(energy_per_nucleon(62))

results = {
    "minimum_A": A_min,
    "E_A_at_minimum_MeV": E_min,
    "E_A_Fe56_MeV": E_Fe,
    "E_A_Ni62_MeV": E_Ni,
    "interpretation": (
        "PP does not repel PP; only PP–NF repulsion. "
        "Merger reduces exposed surface by N^{-1/3}. "
        "Surface + Coulomb + symmetry balance peaks near iron."
    )
}
json.dump(results, open(OUT / "02_strong_force_results.json", "w"), indent=2)
print(json.dumps(results, indent=2))

plt.style.use("seaborn-v0_8-whitegrid")
fig, ax = plt.subplots(figsize=(8, 4.5), constrained_layout=True)
ax.plot(A_values, E_A, "b-", lw=1.6, label="E/A (PP–NF geometric)")
ax.axvline(56, color="r", ls="--", label="Fe-56")
ax.axvline(A_min, color="g", ls=":", label=f"minimum A={A_min}")
ax.set_xlabel("Mass number A")
ax.set_ylabel("Energy per nucleon (MeV)")
ax.set_title("PP–NF Geometric Binding Curve")
ax.legend()
fig.savefig(OUT / "02_binding_curve.png", dpi=150)
plt.close(fig)
print(f"✓ Binding curve written to {OUT/'02_binding_curve.png'}")
