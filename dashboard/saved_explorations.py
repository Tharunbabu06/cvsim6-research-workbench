"""Read-only completed exploration discovery. Never register or resume a worker."""
import json,re
from .domain import ROOT
RUNS=ROOT/'baseline_outputs/dashboard_runs'

def read_saved(jid):
    if not isinstance(jid,str) or not re.fullmatch('[0-9a-f]{32}',jid):raise ValueError('Invalid saved run ID')
    folder=(RUNS/jid).resolve();path=(folder/'result.json').resolve()
    if not folder.is_relative_to(RUNS.resolve()) or not path.is_relative_to(folder) or not path.is_file() or path.stat().st_size>10000000:raise ValueError('Saved exploration unavailable')
    result=json.loads(path.read_text(encoding='utf-8'))
    if result.get('kind')!='explore_fit' or result.get('schema')!='random-exploration-v1' or not result.get('completed_utc') or len(result.get('comparison',[]))!=16:raise ValueError('No compatible completed exploration')
    return result

def listing():
    items=[]
    if RUNS.is_dir():
        for path in RUNS.iterdir():
            try:
                result=read_saved(path.name)
                items.append(dict(id=path.name,created=result['completed_utc'],source=result['source'],seed=result['selection']['seed'],targets=[p['name'] for p in result['target_results']]))
            except (OSError,ValueError,KeyError,TypeError):continue
    return sorted(items,key=lambda x:x['created'],reverse=True)
