"""Read-only completed ODE artifacts; no solver or estimator calls."""
import json,math,re
from .domain import ROOT
RUNS=ROOT/'baseline_outputs/dashboard_runs'
def validate(data):
    if data.get('kind')!='ode':raise ValueError('Only original-ODE histories are supported')
    expected={'time':'s','pressure':'mmHg','volume':'mL','flow':'mL/s'}
    if data.get('trajectory_units')!=expected:raise ValueError('Incompatible or missing trajectory units')
    t=data.get('time',[])
    if len(t)<2 or any(type(v) not in (int,float) or not math.isfinite(v) for v in t) or any(b<=a for a,b in zip(t,t[1:])):raise ValueError('Invalid timestamps')
    for key in ['pressure','volume','flow']:
        a=data.get(key,[])
        if len(a)!=6 or any(len(row)!=len(t) or any(type(v) not in (int,float) or not math.isfinite(v) for v in row) for row in a):raise ValueError('Missing or incompatible '+key+' histories')
    status=data.get('numerical_status',[])
    if not status or any(not s.get('success') for s in status):raise ValueError('Successful ODE status required')
    return data
def read(jid):
    if not re.fullmatch('[a-f0-9]{32}',jid):raise ValueError('Unknown saved run')
    directory=RUNS/jid
    if (directory/'error.txt').exists() or (directory/'cancelled.json').exists():raise ValueError('Run failed or was cancelled')
    return validate(json.loads((directory/'result.json').read_text(encoding='utf-8')))
def listing():
    result=[]
    for directory in sorted(RUNS.iterdir()) if RUNS.exists() else []:
        try:
            d=read(directory.name);result.append(dict(id=directory.name,created=d.get('created_utc',''),start=d['time'][0],end=d['time'][-1]))
        except (ValueError,TypeError,KeyError,OSError):pass
    return result
