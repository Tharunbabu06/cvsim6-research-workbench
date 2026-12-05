import json,time,traceback,hashlib
from datetime import datetime,timezone
from .domain import ROOT,P,REF,UNKNOWN,LOW,HIGH,context,validate_parameters,validate_observations
def execute(directory,kind,payload):
    if kind=='recovery_fit':
        from .recovery import execute_recovery
        return execute_recovery(directory,payload)
    if kind=='planning_fit':
        from .planning import execute_planning
        return execute_planning(directory,payload)
    if kind in ['explore_select','explore_fit']:
        from .exploration import execute_exploration
        return execute_exploration(directory,kind,payload)
    from pathlib import Path
    from checkpoint_windows import write_json
    from pretrained_adapter import np,torch,checked_solve,observe_solver,ode,sha256
    from selection_v2_repeat import Engine,Budget
    d=Path(directory);started=time.perf_counter();torch.set_num_threads(2)
    def status(message):write_json(d/'progress.json',dict(message=message,elapsed_seconds=time.perf_counter()-started))
    try:
        status('Loading trusted local assets')
        result={'kind':kind,'inputs':payload,'created_utc':datetime.now(timezone.utc).isoformat(),'model_commit':'92260f8b5037ecdc5818d6c8725e5d01fddfbe05','solver_sha256':sha256(ROOT/'Solver/cvsim6_simulator.py'),'method':'Original CVSim-6 Radau solver'}
        if kind=='ode':
            x=np.array(validate_parameters(payload['parameters']));status('Solving original ODE')
            with observe_solver() as checks:y,t,pressure,flow,volume=ode.simulator_cvsim6().solve(x,save_traj=True)
            if not all(np.isfinite(v).all() for v in [y,t,pressure,flow,volume]):raise ValueError('Nonfinite ODE trajectory')
            result.update(outputs=np.r_[x[0],y].tolist(),time=t.tolist(),pressure=pressure.tolist(),flow=flow.tolist(),volume=volume.tolist(),numerical_status=checks,trajectory_units={'pressure':'mmHg','volume':'mL','flow':'mL/s','time':'s'})
        elif kind=='synthetic':
            x=np.array(context(payload['parameters']));rng=np.random.default_rng(payload['seed']);x[UNKNOWN]=rng.uniform(np.array(LOW)[UNKNOWN],np.array(HIGH)[UNKNOWN])
            status('Generating one synthetic ODE reference');y,checks=checked_solve(x)
            write_json(d/'private_reference.json',dict(parameters=x.tolist(),clean=y.tolist()))
            result.update(context=context(x.tolist()),observations={str(j):float(y[j]) for j in [1,2,12,13]},synthetic_id=d.name,noise='No added noise in this demonstration; fit weighting uses reviewed noise SDs',numerical_status=checks)
        else:
            params=context(payload['parameters']);obs=validate_observations(payload['combination'],payload['observations'])
            protocol=dict(P);protocol.update(cap_wall_seconds=180,cap_ode_calls=2,cap_optimisations=16,cap_emulator_rows=200000)
            state=dict(counters=dict(ode_calls=0,optimisations=0,emulator_rows=0),events=[],elapsed_seconds=0)
            budget=Budget(protocol,d,state)
            class ProgressEngine(Engine):
                def minimise(self,*args,**kwargs):
                    status(f"Fitting start {budget.count['optimisations']+1}/16")
                    return super().minimise(*args,**kwargs)
            engine=ProgressEngine(protocol,budget);status('Strict checkpoint loading complete')
            fit=engine.fit(np.array(params),obs,payload['seed']);x=engine.physical(np.array(params),fit['best']['z'])
            status('Verifying estimate with original ODE');y=budget.solve(x,'dashboard reconstruction');idx=fit['observed_indices'];values=np.array(fit['revealed_noisy_values'])
            result.update(method='Reviewed bounded 16-start least-squares; input autodiff; SSE compatibility tolerance best+3',parameters=x.tolist(),unknown_indices=UNKNOWN,known_assumption_count=20,fit=fit,outputs=y.tolist(),residuals=[dict(output_index=j,observed=float(v),ODE=float(y[j]),residual=float(y[j]-v)) for j,v in zip(idx,values)],ode_rmse_sigma=float(np.sqrt(np.mean(((y[idx]-values)/engine.noise[idx])**2))),checkpoint_sha256=sha256(engine.path),scaler_hashes={name:sha256(ROOT/'Model/CVSIM6/Structural_id_study'/name) for name in ['X-mu.csv','X-std.csv','Y-mu.csv','Y-std.csv']},counters=budget.count,candidate_spread_label='Candidate spread—not a calibrated confidence interval',supported_caps={k:v for k,v in protocol.items() if k.startswith('cap_')})
            if payload.get('synthetic_id'):
                reference=json.loads((d.parent/payload['synthetic_id']/'private_reference.json').read_text());truth=np.array(reference['parameters']);result['evaluation_after_fitting']=dict(reference_parameters=truth.tolist(),absolute_target_errors=abs(x[UNKNOWN]-truth[UNKNOWN]).tolist(),normalized_target_RMSE=float(np.sqrt(np.mean(((x[UNKNOWN]-truth[UNKNOWN])/(np.array(HIGH)[UNKNOWN]-np.array(LOW)[UNKNOWN]))**2))))
        result['elapsed_seconds']=time.perf_counter()-started
        result['completed_utc']=datetime.now(timezone.utc).isoformat()
        result['dashboard_worker_sha256']=sha256(Path(__file__))
        write_json(d/'result.json',result);status('Completed')
        import csv
        with (d/'outputs.csv').open('w',newline='') as fp:
            w=csv.writer(fp);w.writerow(['output_index','value_native_units']);w.writerows(enumerate(result.get('outputs',[])))
    except BaseException as ex:
        (d/'error.txt').write_text(traceback.format_exc());status('Failed: '+str(ex))
