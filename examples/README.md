# Extended universe-evolution example

`extensive_universe_evolution.py` is an exploratory **2-D periodic particle-field toy simulation**. It deposits cluster weights on a mesh, solves a smoothed attractive field with FFTs, advances particles, and merges close clusters using a periodic KD-tree. It is not a validated cosmological model, a 3-D N-body solver, or a relativistic simulation; the `time` and `kinetic_proxy` fields are model units, not physical observables.

## Run locally

Install dependencies:

```bash
python -m pip install -r examples/requirements.txt
```

Run a moderate experiment:

```bash
python examples/extensive_universe_evolution.py \
  --particles 4000 \
  --steps 1200 \
  --grid-size 192 \
  --seed 7 \
  --output-dir outputs/universe-evolution
```

The script exposes particle count, time steps, mesh resolution, time step, coupling, damping, merge radius, seed, and output location as command-line flags. Runtime and memory increase with those choices. Start with small values, then increase them gradually.

## Run on GitHub

Open **Actions → Extended universe toy simulation → Run workflow**. The manual workflow accepts particle count, step count, and FFT grid size, then stores outputs as the `universe-evolution-results` artifact for 30 days. It runs on demand rather than on every push so larger experiments do not block ordinary CI.

## Outputs

- `history.csv`: sampled cluster count, largest cluster mass, total mass, kinetic proxy, and mean speed.
- `summary.json`: parameters, final state, runtime, and model-status disclaimer.
- `evolution.png`: time-series panels and final mass-density map.
