"""Read-only dependency preflight. Does not import models or run calculations."""
import os,sys
from pathlib import Path
value=os.environ.get('INVAERT_CLONE')
if not value:raise SystemExit('Set INVAERT_CLONE. See docs/EXTERNAL_WORKSPACE.md.')
root=Path(value).expanduser().resolve()
needed=['baseline/pretrained_adapter.py','baseline/measurement_selection.py',
        'baseline/selection_v2_repeat.py','baseline/checkpoint_windows.py',
        'baseline/run_smoke.py','baseline/selection_v2_spec.json',
        'dashboard/recovery.py','dashboard/recovery_spec.json',
        'dashboard/exploration.py','dashboard/exploration_spec.json',
        'dashboard/exploration_freeze.json','dashboard/exploration_implementation_freeze.json',
        'Solver/cvsim6_simulator.py','Model/CVSIM6/Structural_id_study',
        '.venv-baseline/Lib/site-packages','baseline_outputs','config/project_paths.json']
missing=[p for p in needed if not (root/p).exists()]
if missing:
    print('External research workspace is incomplete:')
    for p in missing:print('  '+p)
    raise SystemExit(1)
print('External paths available. No model imports or calculations performed.')
