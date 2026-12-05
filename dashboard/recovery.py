"""Bridge to reviewed external recovery diagnostics; no engine bundled."""
import importlib.util
from pathlib import Path
from .domain import ROOT
_path=ROOT/'dashboard/recovery.py'
if not _path.is_file() or _path.resolve()==Path(__file__).resolve():
    raise RuntimeError('Prepared workspace must provide dashboard/recovery.py and recovery_spec.json; see docs/EXTERNAL_WORKSPACE.md')
_spec=importlib.util.spec_from_file_location('dashboard._prepared_recovery',_path)
_module=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
def __getattr__(name):return getattr(_module,name)
