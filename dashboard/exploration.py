"""Bridge to the reviewed external estimator; no scientific engine is bundled."""
import importlib.util
from pathlib import Path
from .domain import ROOT

path = ROOT / 'dashboard/exploration.py'
if not path.is_file() or path.resolve() == Path(__file__).resolve():
    raise RuntimeError('The prepared INVAERT_CLONE must provide dashboard/exploration.py; see docs/EXTERNAL_WORKSPACE.md.')
spec = importlib.util.spec_from_file_location('dashboard._prepared_exploration', path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
SPEC = module.SPEC
execute_exploration = module.execute_exploration
