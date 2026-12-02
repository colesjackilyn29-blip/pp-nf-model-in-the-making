# PP–NF successor-model architecture specification

> Status: proposed software architecture and governance document. Claims labeled AXIOM in the source are foundational inputs for implementation, not independently verified physics. OPEN CLOSURE items block quantitative successor-model stages until the specified laws are supplied and validated.

## 1. Purpose and provenance framework

This specification defines architecture, state-variable schemas, interface boundaries, and verification ledgers for successor PP–NF computational engines. It distinguishes foundational premises from external data, frozen legacy outputs, historical proposals, demonstrations, and unresolved closures.

### Evidence taxonomy

| Label | Meaning | Repository rule |
|---|---|---|
| AXIOM | User-specified premise defining PP–NF ontology | Encode as an invariant; do not change silently |
| MEASURED / EVALUATED INPUT | External scientific dataset or measurement | Keep read-only as a comparison baseline |
| V1.1.0 RECORD | Frozen equation, script, constant, or output from the legacy package | Preserve immutably as a regression artifact |
| HISTORICAL PROPOSAL | Older parameter, equation, or concept | Keep inactive unless formally promoted and validated |
| TOY ASSUMPTION / OUTPUT | Synthetic or demonstration result | Never cite as empirical evidence |
| OPEN CLOSURE | Missing constitutive law, PDE, EOS, or transition rule | Block Stage 2+ execution until supplied |

## 2. Foundational axioms

1. **A1 — PP identity and charge:** PP cores are discrete, localized, compressible objects. Each core has immutable charge \(q_i=+e\) and is not superposed with another PP identity.
2. **A2 — NF sector:** The NF is a continuous scalar-tension medium represented locally by \(w(x,t)=w_0+\delta w(x,t)\). Its evolution law and units are open.
3. **A3 — Initial topology:** The proposal starts with equal-volume PP and NF sectors in a checkerboard-like configuration, followed by corner breakout and trapped localized NF pockets.
4. **A4 — Global volume trend:** A global ledger identity is \(dV_{\mathrm{NF}}=-dV_{\mathrm{PP}}\). This is bookkeeping, not an independently derived local force law.
5. **A5 — Separate NF states:** Local NF pockets and the bulk NF-deficiency ledger \(D_{\mathrm{NF}}\) are distinct objects and must not be substituted for one another.
6. **A6 — Mass and transition mapping:** Whole-nucleus residual mass is booked to \(D_{\mathrm{NF}}\). Decay and merger events are defined through NF reorientation and outgoing or reconfigured mode bookkeeping.
7. **A7 — No primitive PP–PP attraction:** PP motion must be mediated by NF pressure gradients and boundary stress; direct fundamental PP–PP attraction or repulsion is prohibited.

## 3. State-variable architecture

### PP core

```text
PositiveParticle(
  id: uint64,
  position: Vector3d,
  velocity: Vector3d,
  volume_V: double,
  orientation: Quaternion,
  charge_q: +e
)
```

The charge and identity are immutable. Volume is dynamic, but the pressure-volume law is an open closure.

### NF field state

```text
NegativeField(
  w_potential: Grid3d,
  grad_w: Grid3d,
  background_w0: double
)
```

The field PDE, dispersion relation, boundary conditions, stress tensor, wave speed, and saturation threshold must be specified before Stage 2.

### Additional typed objects

- **NFPocket:** centroid, boundary mesh, local field grid, and bounding PP identifiers.
- **NFMode:** center, amplitude, energy, momentum, effective inertia, and coupling state.
- **NFDeficiencyLedger:** \(D_{\mathrm{NF}}\), residual, reference mass, and counted PP-core number.
- **GlobalVolumeLedger:** PP volume, NF volume, pocket volume, and total domain volume.
- **TransitionRecord:** pre/post PP state, outgoing modes, and mass-energy change.
- **ContinuumBridge:** coarse surface height and slope, optional downstream mapping only.

## 4. Coupled interface dynamics

The frozen legacy Newtonian interface relation is retained only as a V1.1.0 record:

$$
M_i\frac{d\mathbf u_i}{dt}=-V_i\nabla w,
\qquad
M_i=\rho_{\mathrm{NF}}V_i,
\qquad
\mathbf a_i=-\kappa\nabla w,
\quad
\kappa=\frac1{\rho_{\mathrm{NF}}}.
$$

In the legacy package, \(\rho_{\mathrm{NF}}=3.037\times10^{17}\,\mathrm{kg\,m^{-3}}\) was package-specific, not an established universal constant. Cancelling \(V_i\) does not close variable-volume momentum exchange, traction, or radiation behavior.

### Open closures required before Stage 2

1. **PP EOS:** specify a function \(V_i=f(P_{\mathrm{ext}},\dot P_{\mathrm{ext}})\) with reference volume, bulk modulus, compression range, and units.
2. **NF evolution law:** specify \(w(x,t)\), constitutive stress, field momentum density, \(c_{\mathrm{NF}}\), and saturation behavior.
3. **Node/mimicry rules:** define persistence and scattering criteria for localized NF modes.
4. **Gap mechanics:** specify the interstitial gap traction and fusion threshold \(P_{\mathrm{fusion}}\) in terms of local stresses.

## 5. Charge and transition bookkeeping

Every PP core has immutable charge \(+e=1.602176634\times10^{-19}\,\mathrm{C}\). Composite neutrality must be represented through explicit NF modes or field bookkeeping without changing core charge.

A beta-minus event is modeled as internal reorientation from a closed to an open NF interface. The PP core retains its charge. Outgoing electron-like and antineutrino-like modes and their energy and momentum must be represented explicitly.

## 6. Independent conservation ledgers

Successor engines should maintain four separate ledgers:

1. **Volume/topology:** \(\mathrm{m^3}\)
2. **Charge:** Coulombs or elementary charge
3. **Mass-energy:** Joules or MeV
4. **Momentum:** \(\mathrm{kg\,m/s}\) or MeV/c

A balanced condition in one ledger does not imply balance in another.

### Supplied local-lag constants

- Volumetric inertia ratio:

  $$\gamma=(R_e/R_{\mu})^3=(0.877/0.841)^3\approx1.134$$

- Amplitude contrast:

  $$A_{\mathrm{swing}}=1-\gamma^{-1}\approx0.1182$$

- Reaction-volume factor:

  $$V_{\mathrm{reaction}}=V_{\mathrm{PP}}/A_{\mathrm{swing}}\approx8.5V_{\mathrm{PP}}$$

- Legacy sound-speed ratio:

  $$c_{\mathrm{NF}}/c_{\mathrm{PP}}\approx\sqrt{A_{\mathrm{swing}}\gamma}\approx0.366$$

These ratios are model proposals and require explicit derivation and units before use in production simulations.

## 7. Legacy package boundaries

Legacy v1.1.0 files should remain frozen and isolated from successor code. Historical outputs must not be retrofitted or treated as verified physics.

Key audit concerns recorded in the supplied material include:

- a neutron–proton mass-closure identity that reconstructs a measured input;
- a binding curve that is a model output rather than a fit to evaluated data;
- calculated pressure CSV entries that are not raw experimental observations;
- an effective-gravity derivation containing an inconsistent geometric factor.

Successor engines must use independent predictions and held-out evaluated data for verification.

## 8. Optional continuum/KPZ layer

A continuum bridge is downstream of the core ontology. Its parameters cannot be inferred post hoc. Before invoking KPZ universality, derive the mapping from fine-grained PP/NF dynamics and compare converged exponents statistically.

The proposed \(1+1\mathrm{D}\) KPZ targets are:

- roughness exponent \(\alpha=1/2\)
- growth exponent \(\beta=1/3\)
- dynamic exponent \(z=3/2\)

## 9. Staged implementation roadmap

| Stage | Scope | Entry/exit boundary |
|---|---|---|
| 0 | Archive and provenance baseline | Freeze legacy hashes and reproduce historical scripts |
| 1 | Ontology and typed schemas | Pass PP charge, identity, pocket, and deficiency invariants |
| 2 | EOS and field/interface closure | Must pass dimensional, momentum, and energy checks |
| 3 | Charge, residual, and transition bookkeeping | Compare independent predictions against held-out data |
| 4 | Global volume and cosmological solver | Demonstrate stable volume evolution and uncertainty propagation |
| 5 | Continuum/KPZ bridge | Derive coarse-grain parameters and test universality statistically |

## 10. Cross-stage validation checklist

- [ ] PP charge remains immutable at \(+e\).
- [ ] PP identity does not superpose or neutralize.
- [ ] NF pockets are separate from the bulk \(D_{\mathrm{NF}}\) ledger.
- [ ] Every equation has consistent dimensions.
- [ ] Volume, charge, mass-energy, and momentum ledgers are independent.
- [ ] Measured mass differences are not inserted into the predicted output.
- [ ] Evaluation inputs include uncertainty and covariance metadata.
- [ ] Legacy v1.1.0 artifacts remain hash-unaltered and isolated.
- [ ] OPEN CLOSURE items are blocked until explicitly defined and verified.
