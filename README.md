# CVSim-6 Research Workbench

**A local cardiovascular research dashboard for anatomical exploration, saved
synthetic evidence, and conditional parameter estimation.**

Built with **Python 3.10 · FastAPI · Three.js · SVG · Windows CMD**.

> We build upon the published CVSim-6/InVAErt baseline and contribute conditional
> parameter-estimation experiments, measurement comparisons, robustness analysis
> and a local research dashboard.

![Whole-circulation anatomical schematic](docs/images/whole-circulation.png)

## What this repository provides

- **Anatomical heart viewer** — locally served 3D exterior and source-geometry
  cutaway, rotation, zoom, picking and static fallback.
- **Whole circulation** — an anatomical schematic linking the six CVSim-6
  compartments to lungs and body, with keyboard-accessible selection.
- **Recorded ODE playback** — pressures, volumes, signed flows, synchronized
  timeline and linked graphs from existing completed solver artifacts.
- **Research evidence pages** — distinct adaptive, ordering-confirmation,
  nuisance-misspecification and noise-sensitivity findings, when connected to
  the separately prepared evidence workspace.
- **Conditional estimation interface** — bounded multi-start optimisation using
  the authors' pretrained forward emulator, followed by original-ODE verification.

This is a **source-only application snapshot**, not a self-contained distribution
of the original scientific project or all study evidence. The scientific engine,
pretrained weights, scalers, datasets and frozen study implementations remain
external. Their reuse terms have not been cleared by publishing this application.

<p align="center">
  <img src="docs/images/anatomical-heart.png" width="46%" alt="Z-Anatomy exterior in the local viewer">
  <img src="docs/images/anatomical-cutaway.png" width="46%" alt="Source-geometry heart cutaway in the local viewer">
</p>

The 3D geometry and its preview images are attributed to **Z-Anatomy / BodyParts3D**;
see [asset credits and changes](dashboard/static/anatomy/ATTRIBUTION.md).
The schematic is a separate original SVG illustration. Neither is patient anatomy.

## Quick start

### 1. Standalone anatomical preview

Explore the bundled, licensed heart asset without scientific models, weights or
new calculations. From Windows CMD:

```cmd
git clone https://github.com/Tharunbabu06/cvsim6-research-workbench.git
cd cvsim6-research-workbench
py -3.10 -m http.server 8765 --bind 127.0.0.1 --directory dashboard\static
```

Open **http://127.0.0.1:8765/anatomy-preview.html**. Drag to rotate, wheel/pinch
to zoom, arrow keys to rotate and **R** to reset. Use the exterior/cutaway buttons.
This static preview is separate from the full dashboard and does not serve its APIs.

### 2. Full dashboard with an existing prepared research workspace

The full application needs the separately audited workspace described in
[external dependencies](docs/EXTERNAL_WORKSPACE.md). **A vanilla upstream clone
alone is insufficient**: the reviewed local adapter, frozen estimator/specification,
scientific environment and saved evidence must also be available.

```cmd
py -3.10 -m venv .venv-dashboard
.venv-dashboard\Scripts\python.exe -m pip install -r dashboard\requirements.txt
set "INVAERT_CLONE=C:\path\to\prepared\InVAErt4Cardio"
scripts\start_dashboard.cmd
```

Open **http://127.0.0.1:8765** and select **Heart & Circulation** or **Research
results**. Saved pages load existing evidence; simulation/estimation require
explicit button actions. Keep the service bound to loopback. It is not a hosted
clinical application or a multi-user deployment.

Use a separate Python 3.10 environment. Do not modify another project's Python
environment. No CUDA or MPI installation is required by this dashboard.

## Research findings

These are summaries of separate saved synthetic cohorts, not experiments run
by cloning this repository. **Synthetic** means model-generated observations
with known generating parameters and declared artificial noise.

| Study | Scope | Finding |
| --- | --- | --- |
| Original structural workflow | Authors' unchanged validation; 4,120 ODE solves, 31 figures | Successfully executed; not a claim of full numerical paper reproduction |
| Adaptive measurement selection | 20 cases | No clear count-4 benefit: 5 wins, 8 ties, 7 losses versus fixed order |
| Fixed LVEF versus CO | 40 fresh cases; specified noise | Limited ordering confirmation in this conditional synthetic setting |
| Nuisance misspecification | Separate restricted 30-case cohort; five C_v biases | Comparative persistence across the tested grid, with absolute-recovery and per-target limitations |
| Measurement precision | Separate 30-case cohort; five noise scenarios | Grid-wide persistence not established; some primary 99% intervals cross zero |

The ordering comparison's median paired normalized-error effect was **0.055075**,
with a **95% paired-bootstrap interval [0.012527, 0.089538]**. Positive effects
mean lower target-recovery error for the LVEF arm. This is not the difference
between marginal medians, a guarantee for every target, or a clinical result.
See [research scope and metrics](docs/RESEARCH_SCOPE.md).

## Our contributions / upstream foundation

**Our application and evaluation work:** dashboard interfaces, playback and
visualisation, local service integration, conditional measurement comparisons,
robustness analysis, audit tooling and reporting.

**Upstream foundation:** the CVSim-6 equations, original ODE solver, supplied
InVAErt networks, training data, checkpoints, scalers and original validation
scripts belong to the published InVAErt4Cardio work and its cited sources.
We did **not** independently implement that solver or train those networks.
No new InVAErt architecture or trained inverse network was developed here.
Our estimator uses **pretrained forward emulation plus bounded optimisation**.

Upstream: [desResLab/InVAErt4Cardio](https://github.com/desResLab/InVAErt4Cardio),
reference commit `92260f8b5037ecdc5818d6c8725e5d01fddfbe05`.

Tong GG, Sing Long CA, Schiavazzi DE. *InVAErt networks for amortized inference
and identifiability analysis of lumped parameter hemodynamic models*.
[arXiv:2408.08264](https://arxiv.org/abs/2408.08264).

## Repository layout

```text
dashboard/
  app.py, domain.py, worker.py     Local service and external-engine bridge
  evidence.py, trajectories.py    Read-only saved evidence/ODE adapters
  static/                        Dashboard UI, schematic and 3D viewer
    anatomy/                     Licensed optimized heart assets + notices
    vendor/three/                Pinned local renderer + MIT notice
docs/                            Scope, external setup, provenance and images
scripts/                         Windows startup and setup preflight
THIRD_PARTY_NOTICES.md            Attribution and unresolved reuse terms
```

## Verification

The prepared local workspace passed 14 unit/API/static-asset checks. Desktop
1440 px and mobile 390 px browser checks verified selection, recorded values,
playback, route endpoints and error handling, with no calculation requests.
The viewer was tested on Intel integrated graphics; NVIDIA performance and
peak VRAM were not measured. Mobile uses the existing horizontally scrollable
circuit for readable labels.

With the external workspace configured, run:

```cmd
.venv-dashboard\Scripts\python.exe -m pip install -r dashboard\requirements-test.txt
.venv-dashboard\Scripts\python.exe -B -m unittest dashboard.test_app dashboard.test_trajectories dashboard.test_anatomy_assets -v
```

Tests of scientific routes require the external workspace. The anatomy asset
checks can run independently with Python's standard library:

```cmd
py -3.10 -B -m unittest dashboard.test_anatomy_assets -v
```

## Limitations and reuse

- Three parameters are fitted; the other 20 are assumed known exactly, except
  the separate C_v study's 19 known nuisances plus one fixed misspecified input.
- Good reconstruction does not establish accurate or unique parameter recovery.
- Candidate spread is not calibrated uncertainty. Cohorts are not pooled;
  repeated scenarios are not independent people.
- Model domain, assumed noise, surrogate approximation and restricted synthetic
  populations limit conclusions. Equal measurement counts are not equal clinical cost.
- No novelty, universal measurement superiority, clinical validation or
  full-model identification is claimed.
- Upstream scientific assets, original figures, manuscripts, detailed logs,
  environments, private references and runtime jobs are deliberately excluded.
- No blanket software licence is invented. The anatomy and renderer retain their
  own explicit terms; see [third-party notices](THIRD_PARTY_NOTICES.md) and
  [publication scope](docs/PUBLICATION_SCOPE.md).

This public snapshot preserves attribution and application behaviour while
keeping unresolved third-party scientific material outside the repository.
