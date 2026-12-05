# Full-dashboard external workspace

The standalone anatomical preview needs no scientific workspace. The full
FastAPI dashboard deliberately connects to a separately prepared local copy of
the audited research project. This public snapshot does not include the engine,
reviewed scientific adapters, study records or private runtime files.

Set `INVAERT_CLONE` to that workspace before starting. It must contain:

```text
InVAErt4Cardio/
  Solver/, Tools/, Model/          Original source and supplied trusted assets
  baseline/                       Reviewed local adapters and frozen estimator
  dashboard/exploration.py         Reviewed Random Parameter Exploration engine
  dashboard/exploration_*.json      Its settings and integrity records
  .venv-baseline/                  Compatible isolated Python 3.10 environment
  baseline_outputs/               Existing evidence store or valid junction
  config/project_paths.json       Configured evidence-store resolver
  docs/, results/                 Source reports and compact-result manifests
```

The application imports `pretrained_adapter.py`, `measurement_selection.py`,
`selection_v2_repeat.py`, `checkpoint_windows.py`, `run_smoke.py`, and the frozen
`selection_v2_spec.json` from that workspace's `baseline/` directory. They and
their upstream scientific dependencies are excluded from this public package.
**A fresh clone of the authors' repository alone does not provide these helpers.**
The original reviewed workspace must be supplied separately under appropriate
terms. There is no automatic download, regeneration or fallback scientific model.

The application also bridges to that workspace's reviewed
`dashboard/exploration.py` and its three specification/integrity JSON files.
This engine stays external. The bridge preserves its original file location,
checkpoint-specific checks and numerical implementation; it does not copy,
retrain or replace the estimator. A workspace from before the Random Parameter
Exploration update must be prepared before that workflow can run.

Source adapter paths include Windows Python 3.10's `.venv-baseline/Lib/site-packages`.
This application does not install into or change that environment. The separate
`.venv-dashboard` provides the small web dependencies. No CUDA/MPI is required.

## CMD setup

```cmd
cd /d C:\path\to\cvsim6-research-workbench
py -3.10 -m venv .venv-dashboard
.venv-dashboard\Scripts\python.exe -m pip install -r dashboard\requirements.txt
set "INVAERT_CLONE=C:\path\to\prepared\InVAErt4Cardio"
.venv-dashboard\Scripts\python.exe -B scripts\check_external_workspace.py
scripts\start_dashboard.cmd
```

Open http://127.0.0.1:8765. Ctrl+C stops the server. Only one instance should use
this port. The startup preflight checks paths without importing models or running
calculations; API access additionally requires compatible assets and all saved
evidence files. Missing evidence is not replaced with invented results.

## Side effects and limitations

Saved evidence routes are read-only. Explicit calculation buttons can launch
existing local scientific code. New jobs are written under the external
`baseline_outputs/dashboard_runs/` directory, not into this public repository.
Synthetic truth is held separately for evaluator-only checks. Do not expose
the loopback service publicly, upload private references or use patient data.

The complete reproducibility archive, historical interrupted attempts, frozen
protocols, detailed numerical results, paper drafts and authors' plots remain
local. Their omission is explicit: this repository alone is not a full paper
reproduction package. Further release requires a separately reviewed file list
and reuse permissions; public visibility is not evidence of legal clearance.

## Current presentation integration

The prepared workspace must also contain dashboard/planning.py, dashboard/run_trace.py,
and the specifications those modules read. Public modules bridge to their original
locations, preserving scientific hashes. Saved geometry-anchor tests require the
external normalized_mesh.json inspection record; they skip explicitly when absent.

## Recovery diagnostics and matched-start comparison

The current recovery controls additionally require reviewed dashboard/recovery.py
and recovery_spec.json in the external workspace. The bridge loads them at their
original location and preserves the legacy baseline. The optional matched-start
CLI requires research/matched_measurements_v3.py and its external config/protocol.
No raw study records or generating truth are copied into this public snapshot.
See [current update](RECOVERY_AND_MATCHED_STARTS.md).
