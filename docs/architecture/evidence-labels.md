# PP–NF successor-model evidence taxonomy

Use these labels on every model statement, constant, output, test, and source artifact.

| Label | Definition | Repository rule |
|---|---|---|
| `AXIOM` | Foundational user-specified PP–NF premise | Encode as a hard invariant |
| `MEASURED / EVALUATED INPUT` | External evaluated data or measurement | Keep read-only; preserve provenance and uncertainty |
| `V1.1.0 RECORD` | Immutable legacy package equation, constant, script, or output | Preserve as a regression artifact only |
| `HISTORICAL PROPOSAL` | Older concept or parameter not promoted to an active rule | Keep inactive until promoted and validated |
| `TOY ASSUMPTION / OUTPUT` | Synthetic setup or demonstration output | Do not cite as empirical evidence |
| `OPEN CLOSURE` | Missing constitutive law, PDE, EOS, transition rule, or mapping | Block dependent stages |

## State-object separation

- `PP Core`: discrete positive-charge core with dynamic volume.
- `NF Field State`: continuous field potential and gradient.
- `NF Pocket`: localized trapped field region bounded by PP geometry.
- `NF Deficiency Ledger`: bulk scale-dependent residual state.
- `NF Mode`: localized field excitation carrying energy and momentum.
- `Global Volume Ledger`: aggregate bookkeeping for PP, NF, pockets, and domain volume.

## Non-circularity rule

A prediction must not insert the measured quantity it is supposed to predict into an intermediate algebraic term and then claim that the final sum is an independent result. All fit parameters, constants, and input data must be declared before running a held-out comparison.
