# PP–NF Model Materials

This repository contains source records, supporting documentation, and the **PP–NF Newtonian Closure verification package, version 1.1.0**. The package directory preserves the supplied Zenodo-ready scripts, numerical ledgers, plots, and white paper.

## Version 1.1.0 verification package

The package is in [`ppnf_zenodo_package/`](ppnf_zenodo_package/). Run its three reproducibility scripts from the repository root:

```bash
python3 ppnf_zenodo_package/scripts/01_em_mass_closure.py
python3 ppnf_zenodo_package/scripts/02_strong_force_binding.py
python3 ppnf_zenodo_package/scripts/03_micro_macro_universe.py
```

The scripts require Python 3, NumPy, and Matplotlib. They write JSON ledgers and diagnostic plots under `ppnf_zenodo_package/results/`. GitHub Actions runs these scripts on pushes and pull requests to `main`, and on published releases.

Zenodo deposit fields for version 1.1.0 are recorded in [`.zenodo.json`](.zenodo.json). The version-specific DOI is intentionally omitted until Zenodo mints one. Citation details are in [`CITATION.cff`](CITATION.cff).

## Extended evolution example

The separate [2-D particle-field toy simulation](examples/README.md) supports longer configurable runs and can be launched manually through **Actions → Extended universe toy simulation**. It is an exploratory model, not a validated cosmology, and is kept outside the v1.1.0 Zenodo package.

## Retrieve the existing Zenodo file set

The earlier Zenodo record is public and lists 23 files. To download them into `data/zenodo/24050201/`, run:

```bash
python3 scripts/download_zenodo_record.py
```

The script also saves record metadata as `record.json` and checks file checksums when Zenodo provides them. Python 3 is required; no third-party packages are needed.

Source: [Zenodo record 24050201](https://doi.org/10.5281/zenodo.24050201). The record metadata identifies the license as [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); retain attribution and license information when redistributing its files.

## Scientific status

The PP–NF materials describe a proposed framework. They are not independent experimental validation, peer-reviewed acceptance, or scientific consensus. See [`SOURCES.md`](SOURCES.md) for the source inventory.
