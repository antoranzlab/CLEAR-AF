<div align="center">
  <img src="https://raw.githubusercontent.com/antoranzlab/CLEAR-AF/main/docs/clearaf_logo.png" alt="CLEAR-AF logo" width="420">

  # CLEAR-AF

  **C**oordinate-transformed **L**ocal **E**stimation and **A**daptive **R**emoval of **A**uto**F**luorescence.

  A Python package for adaptive, per-pixel autofluorescence subtraction in cyclic multiplexed immunofluorescence (cMIF).
</div>

![CLEAR-AF overview](https://raw.githubusercontent.com/antoranzlab/CLEAR-AF/main/docs/clearaf_overview.png)

## How it works

For each pixel, the autofluorescence baseline (AF) and the measured signal (MS)
define a point in a 2-D intensity space. CLEAR-AF maps this space to polar
coordinates (ρ, φ), where φ is the angle between AF and MS — a larger φ means
the pixel is more likely to contain true signal (TS) rather than pure
background.

The distribution of φ over an image is then classified into one of two
archetypes, using two precomputed cluster medoids as reference templates:

- **Unimodal case** (no / low marker prevalence): φ is modelled as a single
  Gaussian and the AF–TS cut-off is set at a one-sided 95% bound.
- **Bimodal case** (high marker prevalence): φ is modelled as a two-component
  Gaussian mixture and the cut-off is the intersection of the two components.

Pixels above the cut-off are projected back onto the AF distribution to
reconstruct the per-pixel AF component (AF′), and the true signal is estimated
as `TS = MS − AF′`.

## Installation

Install the latest release from PyPI:

```bash
pip install clearaf
```

Or install the development version directly from GitHub:

```bash
pip install "git+https://github.com/antoranzlab/CLEAR-AF.git"
```

Or use the Docker image, which needs no Python installation (see [Docker](#docker)):

```bash
docker pull ghcr.io/antoranzlab/clear-af:latest
```

### Development

To work on the package itself, clone the repository and install it in editable mode:

```bash
git clone https://github.com/antoranzlab/CLEAR-AF.git
cd CLEAR-AF
pip install -e ".[dev]"
```

## Quickstart

The two reference medoids are bundled with the package, so you don't need to
supply them — just point CLEAR-AF at your MS and AF images.

### Command line

Installing the package also installs a `clearaf` command:

```bash
clearaf --ms path/to/MS.tiff --af path/to/AF.tiff \
        --out-ts path/to/output_TS.tiff --out-qc path/to/output_QC.tiff
```

Add `--medoids path/to/custom_medoids.csv` to use your own medoids, and run
`clearaf --help` for all options.

### Python

```python
from clearaf import autofluorescence_subtraction

th, assigned_class, distances = autofluorescence_subtraction(
    input_path_MS="path/to/MS.tiff",
    input_path_AF="path/to/AF.tiff",
    output_path_TS="path/to/output_TS.tiff",
    output_path_QC="path/to/output_QC.tiff",
)
print(f"AF–TS threshold (phi_th): {th}")
print(f"Assigned class: {assigned_class}")
print(f"Distances to medoids: {distances}")
```

To override the bundled medoids with your own CSV, pass `input_path_medoids`:

```python
autofluorescence_subtraction(
    input_path_MS="path/to/MS.tiff",
    input_path_AF="path/to/AF.tiff",
    output_path_TS="path/to/output_TS.tiff",
    output_path_QC="path/to/output_QC.tiff",
    input_path_medoids="path/to/custom_medoids.csv",
)
```

See [`examples/run_clearaf.py`](https://github.com/antoranzlab/CLEAR-AF/blob/main/examples/run_clearaf.py) for a runnable script.

### Docker

The image runs the `clearaf` command. Mount the folder with your images at
`/data` and use paths relative to that folder:

```bash
docker run -v "$PWD":/data ghcr.io/antoranzlab/clear-af \
    --ms MS.tiff --af AF.tiff --out-ts output/TS.tiff --out-qc output/QC.tiff
```

On Linux, add `--rm -u "$(id -u):$(id -g)"` after `docker run` to clean up the
container afterwards and own the output files yourself.

To build the image yourself from a clone of this repository:

```bash
docker build -t clearaf .
```

## API

### `autofluorescence_subtraction(input_path_MS, input_path_AF, output_path_TS, output_path_QC, input_path_medoids=None)`

| Argument | Description |
| --- | --- |
| `input_path_MS` | Path to the mixed-signal image (`.tiff`) to be corrected. |
| `input_path_AF` | Path to the AF reference / baseline image (`.tiff`). |
| `output_path_TS` | Path where the AFS-corrected true-signal image (`.tiff`) is written. |
| `output_path_QC` | Path where an RGB overlay (`.tiff`) of TS, AF and MS is written for QC. |
| `input_path_medoids` | *(optional)* Path to a CSV with the two reference medoids. Defaults to the medoids bundled with the package. |

**Returns** `(tmp_th, assigned_class, distances)`:

- `tmp_th` — the AF–TS cut-off threshold (φ_th) applied to the φ image.
- `assigned_class` — the one-distribution (unimodal) or two-distribution (bimodal) case.
- `distances` — the distance from the query φ distribution to each of the two medoids.

## Citation

If you use CLEAR-AF, please cite the preprint:

> Arnould, A., De Moor, B., De Smet, F., Bosisio, F. M., & Antoranz, A. (2025).
> CLEAR-AF: Improved Autofluorescence Subtraction for Multiplexed Tissue Imaging
> via Polar Transformation and Gaussian Mixture Models. *bioRxiv*.
> https://doi.org/10.1101/2025.11.22.689928

<!-- TODO: replace with the final reference once published and add a CITATION.cff -->

## License

This project is licensed under the KU Leuven License — see [LICENCE.txt](https://github.com/antoranzlab/CLEAR-AF/blob/main/LICENCE.txt) for details.
