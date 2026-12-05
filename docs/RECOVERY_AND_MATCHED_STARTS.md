# Recovery diagnostics and matched starts: 5 December 2026

## Application behavior

Configure and estimate with the existing baseline, then explicitly diagnose,
review a suggested measurement, acquire/reveal it and refit/refine. Fit to supplied
observations, emulator/simulator agreement, synthetic parameter recovery, ambiguity
and computational cost are separate panels. All 16 outputs, exact exports, saved
inspection and actual-event replay remain available. Diagnostic cloud spread,
profiles and sensitivity are not calibrated confidence intervals.

The recovery action explicitly permits up to18 ODE attempts,64 starts including
profiles,180 seconds and7 GiB; it does not silently change the old two-call
baseline. Persistent storage failure must stop; existing upstream source,
checkpoint/scalers and saved studies stay in the prepared external workspace.

## Research limitations

The recovery-v2 pilot retained its confounding limitation: observation count
changed the start stream. The separate v3 comparison fixes that with one persisted
float64 matrix of16 normalised starts per case, identical across all four arms.
It compares original4 observations, planner addition, predeclared RV systolic
pressure and seeded random eligible addition. No simulator refinement in v3.
Same-subset exact cache hits are labelled as ties, not new independent evidence.

The completed three-seen-case check used12 logical cells,9 unique fits,3 cache
hits,144 starts and9 successful ODE checks. Planner versus fixed:0wins/2ties/1loss.
Planner versus random:1win/1tie/1loss. It does not establish superiority. Common-four
fit uses denominator4 for every arm; added-observation residuals are separate.
Prior negative adaptive, restricted positive ordering/C_v and uncertain noise-grid
findings remain intact. No manuscript conclusion was revised.

## Local setup and CLI bridge

Set INVAERT_CLONE to the separately prepared, appropriately authorised scientific
workspace. It must provide the reviewed recovery/matched-start code and frozen
configuration/evidence. A vanilla upstream clone is insufficient.

```cmd
set "INVAERT_CLONE=C:\path\to\prepared\InVAErt4Cardio"
.venv-dashboard\Scripts\python.exe -B scripts\check_external_workspace.py
scripts\start_dashboard.cmd
```

The bridge can inspect external runner options without launching calculations:

```cmd
.venv-dashboard\Scripts\python.exe -B scripts\run_matched_measurements_v3.py --help
```

Actual execution must follow the external frozen protocol and supplied manifest
SHA. The completed attempt refuses overwriting/resume. The30-case option remains
unlaunched and requires separate scientific approval, fresh-seed/cohort review,
frozen analysis/resource limits and the external explicit authorisation flag.
No numerical work is automatically launched by installing or opening the app.

## Publication boundary

This update publishes application controls, external bridges, usage documentation
and tests. It does not publish the full scientific engine, private reference
truth, datasets, weights, source scientific figures, manuscript or deliverable
ZIPs. Those exclusions and unresolved reuse terms remain intentional. Retain
THIRD_PARTY_NOTICES.md and component-specific anatomy/renderer notices. Public
source availability is not a hosted app, clinical validation or asset permission.
