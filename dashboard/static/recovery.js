/* Extend the existing saved-result workflow. No request computes on page load. */
(()=>{
 document.addEventListener('DOMContentLoaded',()=>{
  const legacy=document.querySelector('#measurementPlanning');
  if(legacy&&!legacy.closest('details')){
   const disclosure=document.createElement('details'),summary=document.createElement('summary');
   summary.textContent='Earlier pressure-only planning demo and saved comparisons';
   legacy.before(disclosure);disclosure.append(summary,legacy);
  }
 });
 const old=window.reviewFit;if(!old)return;
 const esc=x=>String(x??'Not available').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const fmt=x=>typeof x==='number'?Number(x.toPrecision(6)).toString():esc(x);
 const table=(headers,rows)=>`<div class="review-table"><table><thead><tr>${headers.map(h=>`<th>${esc(h)}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map(x=>`<td>${x}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
 window.reviewFit=(v,id,meta)=>{
  const el=old(v,id,meta),section=document.createElement('section');section.className='recovery-tools';el.append(section);
  section.innerHTML='<h3>Diagnose → review suggestion → acquire → refit/refine</h3><p>Explicit v2 action: up to 18 original-simulator attempts, 64 starts including MLP profiles, 180 seconds and 7 GiB. This adds computation beyond the original two-call workflow. Sampled diagnostics are not calibrated uncertainty.</p>';
  const r=v.recovery;
  if(r){
   const d=r.diagnostics,p=d.planning,b=r.baseline,targets=v.target_results;
   section.innerHTML+=`<h4>A. Fit to supplied observations</h4><p>Before refinement: MLP ${fmt(b.observation_fit.emulator_rmse_sigma)}, simulator ${fmt(b.observation_fit.ODE_rmse_sigma)} noise SD. After: MLP ${fmt(v.observation_fit.emulator_rmse_sigma)}, simulator ${fmt(v.observation_fit.ODE_rmse_sigma)}. Denominator: ${v.fit.observed_indices.length} supplied measurements. Acquired an additional observation: ${r.acquired?'Yes':'No'}.</p>
   <h4>B. Emulator–simulator agreement · all 16 outputs</h4>${table(['Output','Unit','Supplied for fit?','Supplied value','MLP','Simulator','MLP − simulator','Simulator − observation'],v.comparison.map(x=>[esc(meta.outputs[x.index].description),esc(x.unit),v.fit.observed_indices.includes(x.index)?'Yes':'No',fmt(x.supplied_observation),fmt(x.emulator),fmt(x.ODE),fmt(x.emulator_ODE_signed),fmt(x.ODE_observation_difference)]))}
   <h4>C. Parameter recovery · synthetic evaluator only</h4><p>${v.evaluator?`Before ${fmt(b.evaluator?.normalized_recovery_RMSE)}, after ${fmt(v.evaluator.normalized_recovery_RMSE)} range-normalised RMSE. Lower fit residual does not imply better recovery.`:'Unavailable for manually acquired observations; generating truth is unknown.'}</p>${table(['Target / unit','MLP estimate before refinement','Simulator-selected estimate','Generating value (evaluator)','Absolute error','Error / width','Boundary'],targets.map((t,i)=>[esc(meta.parameters[t.index].description)+' / '+esc(t.unit),fmt(b.target_results[i].estimate),fmt(t.estimate),fmt(t.generating_truth),fmt(t.absolute_error),fmt(t.box_normalized_error),t.boundary_hit?'Within 1%':'Interior']))}
   <h4>D. Ambiguity, boundary and numerical warnings</h4><p>Diagnostics evaluated at the MLP endpoint, before simulator refinement. Noise/range-scaled singular values ${d.singular_values.map(fmt).join(', ')}; derivative finite-difference relative discrepancy ${fmt(d.jacobian_relative_difference)}. Candidate ranges ${d.near_equivalent_ranges.map(fmt).join(', ')}. Boundary distances ${d.boundary_distance.map(fmt).join(', ')}. Local directions, correlations and emulator profiles are descriptive only.</p><details><summary>Profiles, candidate endpoints and weak directions</summary><pre>${esc(JSON.stringify(d,null,2))}</pre></details><p>Simulator failures ${r.refinement.failures.length}; stopped condition ${esc(r.refinement.stopped||'None')}. ${esc(r.refinement.fallback)}</p>
   <h4>E. Computational cost</h4><p>Measured worker ${fmt(v.elapsed_seconds)} seconds; ${v.counters.ode_calls} attempted ODE calls, ${v.counters.optimisations} optimiser starts, ${v.counters.emulator_rows} MLP rows; ${r.cost.exact_cache_hits} exact cached simulator requests. Numerical retries: ${r.cost.numerical_retries}. Historical baseline cost is separate. Replay time does not change calculation time.</p>
   <h4>Suggested additional measurement</h4><p>${esc(p.reason)}. ${p.selected==null?'No observation will be added.':'Suggested: '+esc(meta.outputs[p.selected].description)+' ('+esc(meta.outputs[p.selected].unit)+'). This value has not yet been acquired.'}</p>${table(['Available measurement','Target-pair resolution score','Variance / noise²'],p.available.map(j=>[esc(meta.outputs[j].description),fmt(p.scores[j].pair_resolution_score),fmt(p.scores[j].variance_over_noise)]))}<p>${esc(p.qualification)}</p>`;
  }
  const actions=document.createElement('div');actions.className='workflow-action';section.append(actions);
  const diagnose=document.createElement('button');diagnose.textContent='Diagnose & bounded simulator refinement';actions.append(diagnose);
  let acquire=null,input=null;
  if(r?.diagnostics.planning.selected!=null){
   if(v.source==='manual'){const label=document.createElement('label');label.textContent='Newly acquired observation ('+meta.outputs[r.diagnostics.planning.selected].unit+')';input=document.createElement('input');input.type='number';input.step='any';label.append(input);section.append(label);}
   acquire=document.createElement('button');acquire.textContent=v.source==='synthetic'?'Reveal suggested synthetic observation & refit/refine':'Use acquired observation & refit/refine';actions.append(acquire);
  }
  const status=document.createElement('p');status.setAttribute('role','status');section.append(status);const cancel=document.createElement('button');cancel.textContent='Cancel operation';cancel.hidden=true;section.append(cancel);let running=null;
  async function run(acquired){
   if(running)return;diagnose.disabled=true;if(acquire)acquire.disabled=true;
   try{
    if(acquired&&input&&(input.value===''||!Number.isFinite(Number(input.value))))throw Error('Enter an actually acquired value first.');
    const request=await fetch('/api/jobs',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({kind:'recovery_fit',payload:{source_run:id,acquire:acquired,observation:input?Number(input.value):null}})});const job=await request.json();if(!request.ok)throw Error(job.detail||'Request failed');running=job.id;cancel.hidden=false;
    while(running){const response=await fetch('/api/jobs/'+job.id);const state=await response.json();await window.observeRunTrace?.(job.id,true);status.textContent=(state.progress?.message||'Actual backend stage in trace')+' · '+fmt(state.elapsed_seconds)+' s';
     if(state.status==='running'){await new Promise(resolve=>setTimeout(resolve,500));continue;}
     if(state.status!=='completed')throw Error(state.error||'Operation '+state.status+'; partial evidence retained');
     const card=window.reviewFit(state.result,job.id,meta);document.querySelector('#rxResults').prepend(card);status.textContent='Completed. Compare fit, recovery and costs in the new saved card.';card.scrollIntoView({block:'start'});break;
    }
   }catch(error){status.textContent='Stopped: '+error.message;}finally{running=null;cancel.hidden=true;diagnose.disabled=false;if(acquire)acquire.disabled=false;}
  }
  diagnose.onclick=()=>run(false);if(acquire)acquire.onclick=()=>run(true);cancel.onclick=async()=>{if(running)await fetch('/api/jobs/'+running+'/cancel',{method:'POST'});};
  return el;
 };
})();
