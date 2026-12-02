import json,multiprocessing,time,uuid,threading
from datetime import datetime,timezone
from pathlib import Path
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import FileResponse,JSONResponse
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
    return await call_next(request)
@app.get('/api/metadata')
def meta():return metadata()
@app.get('/api/evidence')
def saved():return evidence()
@app.get('/api/evidence/{key}')
def download(key:str):
    try:return FileResponse(resolve(key))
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
    payload={k:v for k,v in payload.items() if k in ['parameters','seed','combination','observations','synthetic_id']}
    try:
        if kind not in ['ode','synthetic','estimate']:raise ValueError('Unsupported action')
        validate_parameters(payload.get('parameters'))
        if kind in ['synthetic','estimate'] and (type(payload.get('seed')) is not int or not 0<=payload['seed']<=2**32-1):raise ValueError('Seed must be an integer from 0 to 4294967295')
        if kind=='estimate':
            payload['parameters']=context(payload['parameters'])
            if payload.get('synthetic_id'):
                sid=payload['synthetic_id']
                if sid not in jobs or jobs[sid]['kind']!='synthetic' or read_result(jobs[sid])['status']!='completed':raise ValueError('A completed local synthetic example is required')
                ex=json.loads((RUNS/sid/'result.json').read_text());payload['parameters']=ex['context'];payload['observations']=ex['observations']
            obs=validate_observations(payload.get('combination'),payload.get('observations',{}));payload['observations']={str(k):v for k,v in obs.items()}
    except (ValueError,TypeError,KeyError) as ex:raise HTTPException(422,str(ex))
    with lock:
        if any(j['process'].is_alive() for j in jobs.values()):raise HTTPException(409,'One calculation is already running; cancel or wait')
        jid=uuid.uuid4().hex;d=RUNS/jid;d.mkdir();(d/'request.json').write_text(json.dumps(dict(kind=kind,payload=payload,queued_utc=datetime.now(timezone.utc).isoformat()),indent=2))
        proc=multiprocessing.get_context('spawn').Process(target=execute,args=(str(d),kind,payload));proc.start();jobs[jid]=dict(id=jid,kind=kind,process=proc,start=time.monotonic());return {'id':jid}
@app.get('/api/jobs/{jid}')
def job(jid:str):
    if jid not in jobs:raise HTTPException(404,'Unknown session job')
    return read_result(jobs[jid])
@app.post('/api/jobs/{jid}/cancel')
def cancel(jid:str):
    if jid not in jobs:raise HTTPException(404,'Unknown job')
    j=jobs[jid]
    if j['process'].is_alive():j['cancelled']=True;j['process'].terminate();j['process'].join(timeout=5);(RUNS/jid/'cancelled.json').write_text(json.dumps({'status':'cancelled','partial_artifacts_retained':True}))
    return read_result(j)
@app.get('/api/jobs/{jid}/download/{name}')
def artifact(jid:str,name:str):
    if jid not in jobs or name not in ['result.json','outputs.csv']:raise HTTPException(404,'Artifact not available')
    if read_result(jobs[jid])['status']!='completed':raise HTTPException(409,'Job must complete first')
    return FileResponse(RUNS/jid/name,filename=name)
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
