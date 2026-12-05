import json,multiprocessing,time,uuid,threading
from datetime import datetime,timezone
from pathlib import Path
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import FileResponse,JSONResponse,RedirectResponse
from fastapi.staticfiles import StaticFiles
from .domain import ROOT,metadata,validate_parameters,validate_observations,context
from .evidence import evidence,resolve
from .worker import execute
APP=Path(__file__).parent;RUNS=ROOT/'baseline_outputs/dashboard_runs';RUNS.mkdir(exist_ok=True)
app=FastAPI(title='CVSim-6 Research Workbench',docs_url='/api/docs')
jobs={};lock=threading.Lock()
@app.middleware('http')
async def local_guard(request:Request,call_next):
    if request.method=='POST':
        origin=request.headers.get('origin')
        if origin and origin not in ['http://127.0.0.1:8765','http://localhost:8765']:return JSONResponse({'detail':'Local-origin requests only'},status_code=403)
    response=await call_next(request)
    if request.method=='GET' and (request.url.path=='/' or request.url.path.endswith(('.html','.js','.css'))):
        response.headers['Cache-Control']='no-cache, max-age=0, must-revalidate'
        response.headers['X-Workbench-UI']='circulation-3d-r8'
    return response
@app.get('/api/metadata')
def meta():return metadata()
@app.get('/api/exploration/config')
def exploration_config():
    from .exploration import SPEC
    return SPEC
@app.get('/api/evidence')
def saved():return evidence()
@app.get('/api/exploration/saved')
def saved_explorations():
    from .saved_explorations import listing
    return listing()
@app.get('/api/planning/sources')
def planning_sources():
    from .planning import sources
    return sources()
@app.get('/api/planning/saved')
def planning_saved():
    from .planning import saved_comparisons
    return saved_comparisons()
@app.get('/api/reports')
def report_catalog():
    from .reports import catalog
    return catalog()
@app.get('/api/reports/{key}')
def report_reader(key:str):
    from .reports import read_report
    try:return read_report(key)
    except (KeyError,OSError,ValueError,UnicodeError):raise HTTPException(404,'Report unavailable. Return to Figures & Reports to choose another item.')
@app.get('/api/evidence/{key}')
def download(key:str,download:bool=False):
    try:
        path=resolve(key);suffix=path.suffix.lower()
        if suffix=='.md' and not download:return RedirectResponse('/#report='+key,status_code=303)
        media={'.csv':'text/csv','.json':'application/json','.md':'text/markdown','.txt':'text/plain'}.get(suffix)
        attachment=download or suffix in ['.csv','.json','.md','.txt']
        return FileResponse(path,filename=path.name if attachment else None,media_type=media,headers={'X-Content-Type-Options':'nosniff'})
    except (KeyError,FileNotFoundError):raise HTTPException(404,'Evidence ID unavailable')

def read_result(j):
    d=RUNS/j['id'];process=j['process'];alive=process.is_alive()
    state='running' if alive else ('cancelled' if j.get('cancelled') else 'completed' if (d/'result.json').exists() else 'failed')
    progress={}
    try:progress=json.loads((d/'progress.json').read_text())
    except (FileNotFoundError,json.JSONDecodeError):pass
    result=json.loads((d/'result.json').read_text()) if state=='completed' else None
    return dict(id=j['id'],kind=j['kind'],status=state,elapsed_seconds=time.monotonic()-j['start'] if alive else progress.get('elapsed_seconds',0),progress=progress,result=result,error=(d/'error.txt').read_text() if (d/'error.txt').exists() else None)
@app.post('/api/jobs')
def start(body:dict):
    kind=body.get('kind');payload=body.get('payload',{})
    if not isinstance(payload,dict):raise HTTPException(422,'Payload must be an object')
    payload={k:v for k,v in payload.items() if k in ['parameters','seed','combination','observations','synthetic_id','measurements','selection_id','source','source_run','parent_run','addition','acquire','observation']}
    try:
        if kind not in ['ode','synthetic','estimate','explore_select','explore_fit','planning_fit','recovery_fit']:raise ValueError('Unsupported action')
        if kind not in ['explore_fit','planning_fit','recovery_fit']:validate_parameters(payload.get('parameters'))
        if kind=='recovery_fit':
            from .saved_explorations import read_saved
            from math import isfinite
            source=read_saved(payload.get('source_run',''))
            if type(payload.get('acquire',False)) is not bool:raise ValueError('Acquisition must be explicit')
            acquire=payload.get('acquire',False);observation=None
            if acquire:
                suggestion=source.get('recovery',{}).get('diagnostics',{}).get('planning',{}).get('selected')
                if suggestion is None:raise ValueError('No useful saved suggestion; cannot acquire')
                if source['source']=='manual':
                    observation=payload.get('observation')
                    if type(observation) not in [int,float] or not isfinite(observation):raise ValueError('Enter the newly acquired measurement; no fabricated value')
            payload=dict(source_run=payload['source_run'],acquire=acquire,observation=observation)
        if kind=='planning_fit':
            from .saved_explorations import read_saved
            from .planning import source_record
            recorded=source_record(payload.get('source_run',''))
            if not recorded['selection']['accepted']:raise ValueError('Accepted recorded selection required')
            source=payload.get('source',recorded['source'])
            if source not in ['synthetic','manual']:raise ValueError('Choose synthetic or manual observations')
            parent=payload.get('parent_run');addition=payload.get('addition')
            ids=[1,2]
            if parent:
                previous=read_saved(parent)
                if previous.get('planning',{}).get('source_run')!=payload['source_run'] or previous['planning']['measurements']!=[1,2] or previous['source']!=source:
                    raise ValueError('Use the matching pressure-only before run')
                if type(addition) is not int or addition not in [12,13]:raise ValueError('Choose LVEF or cardiac output')
                ids=[addition]
            observed=payload.get('observations',{})
            if source=='manual':
                from math import isfinite
                if not isinstance(observed,dict) or any(type(observed.get(str(j))) not in [int,float] or not isfinite(observed[str(j)]) for j in ids):raise ValueError('Finite supplied measurements required')
                if 12 in ids and not 0<=observed['12']<=1:raise ValueError('LVEF must be a fraction in [0,1]')
                if 13 in ids and observed['13']<=0:raise ValueError('Cardiac output must be positive L/min')
            payload=dict(source_run=payload['source_run'],parent_run=parent,addition=addition,source=source,observations={str(j):observed[str(j)] for j in ids} if source=='manual' else {})
        if kind=='explore_select':
            from .exploration import seeds,measurement_indices,valid_physical
            seeds(payload.get('seed'));payload['measurements']=measurement_indices(payload.get('measurements'))
            if not valid_physical(payload['parameters']):raise ValueError('Invalid physical reference context')
        if kind=='explore_fit':
            from .exploration import SPEC,identity
            sid=payload.get('selection_id')
            if not isinstance(sid,str) or len(sid)!=32 or any(c not in '0123456789abcdef' for c in sid):raise ValueError('Valid completed selection ID required')
            if sid not in jobs or jobs[sid]['kind']!='explore_select' or read_result(jobs[sid])['status']!='completed':raise ValueError('Complete parameter selection before fitting')
            selected=json.loads((RUNS/sid/'result.json').read_text())
            if selected['selection']['schema']!=SPEC['version'] or not selected['selection']['accepted']:raise ValueError('Selection was not accepted under current strategy')
            if selected['identity']!=identity():raise ValueError('Selection code/assets changed; choose unknowns again')
            source=payload.get('source')
            if source not in ['manual','synthetic']:raise ValueError('Choose manual or synthetic observation source')
            observed=payload.get('observations',{})
            if source=='manual':
                from math import isfinite
                if not isinstance(observed,dict):raise ValueError('Manual observations must be an object')
                if any(type(observed.get(str(j))) not in [int,float] or not isfinite(observed[str(j)]) for j in selected['selection']['measurements']):raise ValueError('Finite values required for every selected measurement')
                if '12' in observed and 12 in selected['selection']['measurements'] and not 0<=observed['12']<=1:raise ValueError('LVEF must be entered as a fraction from0 to1')
            # Discard client context, target indices, seed, truth and unselected observations.
            payload={'selection_id':sid,'selection':selected['selection'],'source':source,
                'observations':{str(j):observed[str(j)] for j in selected['selection']['measurements']} if source=='manual' else {}}
        if kind in ['synthetic','estimate'] and (type(payload.get('seed')) is not int or not 0<=payload['seed']<=2**32-1):raise ValueError('Seed must be an integer from 0 to 4294967295')
        if kind=='estimate':
            payload['parameters']=context(payload['parameters'])
            if payload.get('synthetic_id'):
                sid=payload['synthetic_id']
                if sid not in jobs or jobs[sid]['kind']!='synthetic' or read_result(jobs[sid])['status']!='completed':raise ValueError('A completed local synthetic example is required')
                ex=json.loads((RUNS/sid/'result.json').read_text());payload['parameters']=ex['context'];payload['observations']=ex['observations']
            obs=validate_observations(payload.get('combination'),payload.get('observations',{}));payload['observations']={str(k):v for k,v in obs.items()}
    except (ValueError,TypeError,KeyError,OSError) as ex:raise HTTPException(422,str(ex))
    with lock:
        if any(j['process'].is_alive() for j in jobs.values()):raise HTTPException(409,'One calculation is already running; cancel or wait')
        jid=uuid.uuid4().hex;d=RUNS/jid;d.mkdir();(d/'request.json').write_text(json.dumps(dict(kind=kind,payload=payload,queued_utc=datetime.now(timezone.utc).isoformat()),indent=2))
        proc=multiprocessing.get_context('spawn').Process(target=execute,args=(str(d),kind,payload));proc.start();jobs[jid]=dict(id=jid,kind=kind,process=proc,start=time.monotonic());return {'id':jid}
@app.get('/api/jobs/{jid}')
def job(jid:str):
    if jid not in jobs:
        from .saved_explorations import read_saved
        try:
            result=read_saved(jid)
            return dict(id=jid,kind='explore_fit',status='completed',result=result,error=None,elapsed_seconds=result['elapsed_seconds'],progress={'message':'Saved completed exploration; no calculation'})
        except (OSError,ValueError,KeyError,TypeError):raise HTTPException(404,'Unknown session job or saved exploration')
    return read_result(jobs[jid])
@app.get('/api/jobs/{jid}/trace')
def job_trace(jid:str,download:bool=False):
    import re
    if not re.fullmatch('[a-f0-9]{32}',jid):raise HTTPException(404,'Unknown trace')
    path=(RUNS/jid/'trace.json').resolve()
    if not path.is_relative_to(RUNS.resolve()) or not path.is_file():return dict(available=False,message='No measured timeline was recorded for this historical run.')
    if path.stat().st_size>1000000:raise HTTPException(422,'Trace exceeds display limit')
    value=json.loads(path.read_text(encoding='utf-8'))
    if value.get('schema')!='run-trace-v1':raise HTTPException(422,'Unsupported trace schema')
    if download:return FileResponse(path,filename='run-trace.json',media_type='application/json')
    return dict(available=True,**value)
@app.post('/api/jobs/{jid}/cancel')
def cancel(jid:str):
    if jid not in jobs:raise HTTPException(404,'Unknown job')
    j=jobs[jid]
    if j['process'].is_alive():j['cancelled']=True;j['process'].terminate();j['process'].join(timeout=5);(RUNS/jid/'cancelled.json').write_text(json.dumps({'status':'cancelled','partial_artifacts_retained':True}))
    return read_result(j)
@app.get('/api/jobs/{jid}/download/{name}')
def artifact(jid:str,name:str):
    if name not in ['result.json','outputs.csv','parameters.csv','failure.json']:raise HTTPException(404,'Artifact not available')
    if jid in jobs:
        if read_result(jobs[jid])['status']!='completed' and name!='failure.json':raise HTTPException(409,'Job must complete first')
    else:
        from .saved_explorations import read_saved
        try:read_saved(jid)
        except (OSError,ValueError,KeyError,TypeError):raise HTTPException(404,'Saved artifact unavailable')
        if name=='failure.json':raise HTTPException(404,'Artifact not available')
    path=(RUNS/jid/name).resolve()
    if not path.is_relative_to((RUNS/jid).resolve()) or not path.is_file():raise HTTPException(404,'Artifact not available')
    return FileResponse(path,filename=name,media_type='text/csv' if name.endswith('.csv') else 'application/json',headers={'X-Content-Type-Options':'nosniff'})
@app.get('/api/trajectories')
def trajectories():
    from .trajectories import listing
    return listing()
@app.get('/api/trajectories/{jid}')
def trajectory(jid:str):
    from .trajectories import read
    try:return read(jid)
    except (ValueError,TypeError,KeyError,OSError) as error:raise HTTPException(422,str(error))
app.mount('/',StaticFiles(directory=APP/'static',html=True),name='frontend')
