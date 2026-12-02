/* Original schematic SVG; recorded samples only in ODE mode. */
(()=>{
const root=document.querySelector('#heartApp'),names=['Left ventricle','Systemic arteries','Systemic veins','Right ventricle','Pulmonary arteries','Pulmonary veins'];
const roles=['Pumps toward the systemic arteries.','Distributes flow to the body.','Returns systemic blood toward the right ventricle.','Pumps toward the pulmonary arteries.','Carries flow toward the lungs.','Returns pulmonary blood toward the left ventricle.'];
const inlet=[0,1,2,3,4,5],outlet=[1,2,3,4,5,0];
const edges=[[5,0,0],[0,1,1],[1,2,2],[2,3,3],[3,4,4],[4,5,5]];
let offsets=Array(6).fill(0),peaks=Array(6).fill(1);
let painted=0;
let data=null,time=0,chosen=0,playing=!matchMedia('(prefers-reduced-motion: reduce)').matches,token=0,last=null,raf;
root.innerHTML=`<article><p id="heartMode" role="status"></p><label>Existing completed original-ODE run <select id="heartRuns"><option value="">Choose a saved run</option></select></label><div class="heart-controls"><button id="heartRefresh">Refresh runs</button><button id="heartLoad">Load selection</button><button id="heartReset">Illustration mode</button><button id="heartPlay">Play / pause</button><button id="heartRestart">Restart</button><label>Playback speed<select id="heartSpeed"><option>.25</option><option>.5</option><option selected>1</option><option>2</option></select></label></div><p id="heartRun">No run loaded</p><p id="heartError" role="alert"></p><input id="heartTimeline" aria-label="Playback timeline" type="range" min="0" max="6" step="any" value="0"><p id="heartClock"></p><p class="muted">On small screens, scroll the diagram horizontally; use the compartment selector for readable details.</p><div class="heart-stage" tabindex="0" aria-label="Scrollable circulation illustration"><svg xmlns="http://www.w3.org/2000/svg" id="heartScene" viewBox="0 0 900 820" role="group" aria-label="Anterior anatomical schematic: right ventricle on viewer left, left ventricle on viewer right; parallel lung routes and body circulation">
<defs>
 <linearGradient id="heartMuscle" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#f7b5a9"/><stop offset=".5" stop-color="#cf5261"/><stop offset="1" stop-color="#79283c"/></linearGradient>
 <linearGradient id="heartArtery"><stop stop-color="#e45e64"/><stop offset=".5" stop-color="#bd354c"/><stop offset="1" stop-color="#92223a"/></linearGradient>
 <linearGradient id="heartVein"><stop stop-color="#65b9d6"/><stop offset=".55" stop-color="#2b86b2"/><stop offset="1" stop-color="#225780"/></linearGradient>
 <linearGradient id="heartPulmonaryExchange"><stop offset="0" stop-color="#427fa6"/><stop offset=".38" stop-color="#427fa6"/><stop offset=".55" stop-color="#bd5264"/><stop offset="1" stop-color="#bd5264"/></linearGradient>
 <linearGradient id="heartSystemicExchange" x1="1" y1="0" x2="0" y2="0"><stop stop-color="#bd5264"/><stop offset=".45" stop-color="#bd5264"/><stop offset=".6" stop-color="#427fa6"/><stop offset="1" stop-color="#427fa6"/></linearGradient>
 <radialGradient id="heartLung"><stop stop-color="#fff1ee"/><stop offset="1" stop-color="#d7aeb6"/></radialGradient>
</defs>
<rect width="900" height="820" rx="24" fill="#f0f6f7"/>
<text x="35" y="34" fill="#526a79" font-size="16">Anterior anatomical schematic · patient right at viewer left</text>
<!-- Original drawn illustration. Reference image is a visual guide, not copied artwork. -->
<path d="M296 104 C247 73 204 109 174 164 C146 214 142 271 170 312 C205 330 270 319 309 283Z M604 104 C653 73 696 109 726 164 C754 214 758 271 730 312 C695 330 630 319 591 283Z" fill="url(#heartLung)" stroke="#b38d9d" stroke-width="3"/>
<path d="M450 85V143 M450 138L253 185 M450 138L647 185" stroke="#a1b4bb" stroke-width="9" fill="none"/>
<text x="178" y="146" font-size="18">Right lung</text><text x="636" y="146" font-size="18">Left lung</text>
<rect x="245" y="681" width="410" height="109" rx="30" fill="#dce8e9" stroke="#96afb4"/>
<text x="450" y="708" text-anchor="middle" font-size="19">Body circulation</text>
<!-- Small capillary beds are visual context, not extra numerical compartments. -->
<g fill="none" stroke="#be8c9d" stroke-width="3" opacity=".7">
 <path d="M217 209L273 196 M219 218L281 209 M223 227L283 223 M230 236L280 237"/>
 <path d="M620 204L673 212 M616 215L680 225 M619 229L676 237"/>
 <path d="M310 730V763 M345 730V763 M380 730V763 M415 730V763 M450 730V763 M485 730V763 M520 730V763 M555 730V763 M590 730V763"/>
</g>
<g id="heartPaths"/>
<!-- Parallel pulmonary branch: both lungs feed the same aggregate PV state.
     Only one recorded PA→PV flow exists; this branch has no invented split flow. -->
<g id="heartLungBranches" fill="none" stroke-width="13">
 <path d="M285 275 C245 265 220 245 218 218" stroke="#427fa6"/>
 <path d="M218 218 C218 185 250 175 273 195 C298 216 283 244 307 254" stroke="url(#heartPulmonaryExchange)"/>
 <path d="M307 254 C396 277 520 305 615 275" stroke="#bd5264"/>
 <path d="M285 275 C398 186 578 173 640 190" stroke="#427fa6"/>
 <path d="M640 190 C691 196 697 245 658 259" stroke="url(#heartPulmonaryExchange)"/>
 <path d="M658 259 C642 266 628 271 615 275" stroke="#bd5264"/>
</g>
<g id="heartAnatomicalSchematic">
 <desc>Original schematic cut-open illustration informed by anatomical references and the inspected Z-Anatomy heart. Stylised atria, valves and ventricular walls are anatomical context only, not verified source-mesh cutaway geometry.</desc>
 <!-- Great vessels connect to existing model pathways drawn behind the heart. -->
 <path d="M338 431 L338 303 M338 566 L338 632" fill="none" stroke="#205578" stroke-width="31"/>
 <path d="M338 431 L338 303 M338 566 L338 632" fill="none" stroke="url(#heartVein)" stroke-width="24"/>
 <path d="M484 395 L484 315 C484 255 525 243 551 275 C567 294 576 316 584 339" fill="none" stroke="#8c2638" stroke-width="38"/>
 <path d="M484 395 L484 315 C484 255 525 243 551 275 C567 294 576 316 584 339" fill="none" stroke="url(#heartArtery)" stroke-width="30"/>
 <path d="M493 276 L486 244 M516 263 L521 231 M540 266 L553 238" stroke="#b93448" stroke-width="15"/>
 <path d="M444 395 C466 353 458 326 427 307 L380 292" fill="none" stroke="#225780" stroke-width="31"/>
 <path d="M444 395 C466 353 458 326 427 307 L380 292" fill="none" stroke="url(#heartVein)" stroke-width="24"/>
 <path d="M342 345 C383 316 455 320 500 324 C549 315 590 338 604 385 C627 445 605 538 565 616 L548 645 C495 643 431 613 389 579 C347 542 326 500 321 451 C313 406 320 369 342 345Z" fill="url(#heartMuscle)" stroke="#713749" stroke-width="5"/>
 <!-- Atria and stylised valve folds are decorative context, without state values. -->
 <path d="M339 390 C326 354 350 336 376 341 C407 345 421 371 408 403 C387 427 349 428 339 390Z" fill="#9e3043" stroke="#f5b8a5" stroke-width="8"/>
 <path d="M519 374 C527 341 566 337 585 361 C604 386 591 420 568 429 C542 432 514 404 519 374Z" fill="#9e3043" stroke="#f5b8a5" stroke-width="8"/>
 <path d="M350 397 Q375 370 402 386 M537 392 Q560 365 581 384" fill="none" stroke="#772237" stroke-width="5"/>
 <path d="M353 423 Q377 445 407 418 M524 430 Q551 451 578 424" fill="none" stroke="#fff1d7" stroke-width="7"/>
 <!-- Broad anterior RV and thicker-walled LV, with an oblique septal contour. -->
 <path d="M348 448 C370 425 411 432 438 460 C456 489 462 532 501 585 C450 579 388 548 363 509 C349 487 343 466 348 448Z" fill="#c94355" stroke="#f4aa96" stroke-width="10"/>
 <path d="M500 451 C520 425 561 435 574 469 C593 514 567 594 548 619 C514 605 494 565 491 522 C485 487 488 467 500 451Z" fill="#ac3048" stroke="#f5ad98" stroke-width="16"/>
 <path d="M458 440 C478 471 480 510 489 545 C500 585 526 615 548 632" fill="none" stroke="#ffd0b2" stroke-width="11"/>
 <path d="M364 447L389 467 M401 438L414 469 M525 444L517 476 M564 448L549 479" fill="none" stroke="#ffead1" stroke-width="3"/>
 <text x="373" y="383" text-anchor="middle" fill="#ffe8df" font-size="14">RA*</text><text x="556" y="388" text-anchor="middle" fill="#ffe8df" font-size="14">LA*</text>
</g>
<g id="heartParticles"/>
<g id="heartCompartments"/>
<text x="450" y="811" text-anchor="middle" font-size="14" fill="#526a79">* Atria and illustrated valves: anatomical context only. Six selectable model compartments.</text>
</svg></div><p><b>Red / blue:</b> conceptual oxygenated / deoxygenated routes. CVSim-6 does not calculate oxygen concentration. Six model compartments, not six heart chambers; decorative lungs and anatomy introduce no independently simulated atria or states.</p><p class="muted">Flow paths and particle speeds are illustrative, not physical 3D blood velocity. No CFD or reconstructed wall motion. In ODE mode values and graph cursor use the nearest recorded sample (no interpolation).</p></article><article><label>Compartment<select id="heartCompartment"><option value="0">Left ventricle</option><option value="1">Systemic arteries</option><option value="2">Systemic veins</option><option value="3">Right ventricle</option><option value="4">Pulmonary arteries</option><option value="5">Pulmonary veins</option></select></label><h2 id="heartName"></h2><p id="heartRole"></p><div id="heartValues"></div><label>Linked history<select id="heartMetric"><option value="pressure">Pressure (mmHg)</option><option value="volume">Volume (mL)</option><option value="flow">Outlet flow (mL/s)</option></select></label><div class="heart-stage"><svg id="heartGraph" viewBox="0 0 800 220" role="img" aria-label="Selected recorded history and synchronized cursor"></svg></div><p>Original CVSim-6 model/solver: Tong, Sing Long and Schiavazzi. Illustration and playback interface: local dashboard extension. Neural scalar estimates do not generate these waveforms.</p></article>`;
const q=id=>root.querySelector('#'+id),pos=[[532,510],[780,550],[120,550],[392,485],[285,275],[615,275]],colors=['#be344d','#be344d','#246db0','#246db0','#246db0','#be344d'];
const paths=['M615 275 C628 330 598 345 560 360 C539 384 534 435 532 510','M532 510 C528 464 495 433 484 398 L484 315 C484 255 525 243 551 275 C582 322 675 364 780 550','M780 550 C815 640 740 718 650 746 C550 762 350 762 250 746 C170 718 90 640 120 550','M120 550 C180 610 270 640 338 610 L338 430 C340 398 373 411 392 485','M392 485 C414 451 441 413 456 367 C466 336 449 314 427 307 C372 291 333 288 285 275','M285 275 C245 265 220 245 218 218 C218 185 250 175 273 195 C298 216 283 244 307 254 C396 277 520 305 615 275'];
q('heartPaths').innerHTML=paths.map((d,i)=>`<path id="heartPath${i}" d="${d}" fill="none" stroke="${i===2?'url(#heartSystemicExchange)':i===5?'none':i===0||i===1?'#bd5264':'#427fa6'}" stroke-width="12" opacity=".65"/>`).join('');
q('heartCompartments').innerHTML=pos.map(([x,y],i)=>`<g tabindex="0" role="button" aria-label="${names[i]}" data-heart="${i}" style="cursor:pointer"><title>${roles[i]}</title><ellipse id="heartNode${i}" cx="${x}" cy="${y}" rx="${i===0||i===3?54:67}" ry="40" fill="${colors[i]}" stroke="white" stroke-width="3"/><text x="${x}" y="${y-3}" text-anchor="middle" fill="white" font-size="17">${names[i].split(' ')[0]}</text><text x="${x}" y="${y+15}" text-anchor="middle" fill="white" font-size="17">${names[i].split(' ').slice(1).join(' ')}</text></g>`).join('');
q('heartParticles').innerHTML=edges.map((_,i)=>`<circle id="heartDot${i}" r="6" fill="#fff" stroke="#2f566b" stroke-width="2"/>`).join('');
function index(){if(!data)return 0;let lo=0,hi=data.time.length-1;while(lo<hi){let m=(lo+hi)>>1;if(data.time[m]<time)lo=m+1;else hi=m}return lo>0&&time-data.time[lo-1]<data.time[lo]-time?lo-1:lo}
function render(){q('heartCompartment').value=chosen;const k=index(),t=data?data.time[k]:time;q('heartMode').textContent=data?'ODE-driven playback on generic anatomy - spatial paths are illustrative.':'Illustrative animation - no ODE simulation loaded.';q('heartName').textContent=names[chosen];q('heartRole').textContent=roles[chosen];let phase='Not available';const pars=data?.inputs?.parameters;if(pars&&pars[0]>0&&pars[2]>0&&pars[2]<1){let f=(t%(60/pars[0]))/(60/pars[0]);phase=`${f<pars[2]?'Systole':'Diastole'} (model cycle ${(f*100).toFixed(1)}%)`;}q('heartClock').textContent=`${data?'Recorded':'Illustration'} time: ${t.toFixed(3)} s · Heartbeat phase: ${phase}`;q('heartTimeline').value=time;q('heartPlay').textContent=playing?'Pause':'Play';
const value=(key,i,unit)=>data?`${data[key][i][k].toFixed(3)} ${unit}`:'Not available';q('heartValues').textContent=`Pressure: ${value('pressure',chosen,'mmHg')} · Volume: ${value('volume',chosen,'mL')} · Inlet: ${value('flow',inlet[chosen],'mL/s')} · Outlet: ${value('flow',outlet[chosen],'mL/s')}`;
pos.forEach((_,i)=>{q('heartNode'+i).setAttribute('stroke',i===chosen?'#ffd465':'white');if(i===0||i===3)q('heartNode'+i).setAttribute('rx',54*(data?1:1+.035*Math.sin(time*2*Math.PI)));});
edges.forEach((edge,i)=>{let f=data?data.flow[i][k]:1;let mag=data?Math.min(1,Math.abs(f)/peaks[i]):1;let fraction=((offsets[i])%1+1)%1;let path=q('heartPath'+i),p=path.getPointAtLength(fraction*path.getTotalLength()),dot=q('heartDot'+i);dot.setAttribute('cx',p.x);dot.setAttribute('cy',p.y);dot.setAttribute('opacity',Math.abs(f)<1e-10?0:.35+.65*mag)});
window.dispatchEvent(new CustomEvent('heart-state',{detail:{chosen,sampleIndex:k,recordedTime:t,mode:data?'ode':'illustration'}}));
const metric=q('heartMetric').value,g=q('heartGraph');const empty=q('heartEmptyGraph');g.hidden=!data;g.parentElement.hidden=!data;q('heartMetric').parentElement.hidden=!data;if(empty)empty.hidden=!!data;if(!data){g.innerHTML='';return;}const series=data[metric][metric==='flow'?outlet[chosen]:chosen],min=Math.min(...series),max=Math.max(...series),span=max-min||1,start=data.time[0],end=data.time.at(-1),xx=v=>45+710*(v-start)/(end-start),yy=v=>180-150*(v-min)/span;g.innerHTML=`<path d="M45 25V180H770" stroke="#a1b4bb" fill="none"/><polyline points="${series.map((v,i)=>`${xx(data.time[i])},${yy(v)}`).join(' ')}" stroke="${colors[chosen]}" fill="none" stroke-width="1.5"/><path d="M${xx(t)} 25V180" stroke="#a36d06" stroke-width="2"/><text x="48" y="18">${max.toFixed(2)} / ${min.toFixed(2)} ${metric==='pressure'?'mmHg':metric==='volume'?'mL':'mL/s'}</text><text x="320" y="210">Recorded time (s)</text>`;}
async function refresh(){try{let r=await fetch('/api/trajectories');if(!r.ok)throw Error('Saved runs unavailable');let list=await r.json();q('heartRuns').replaceChildren(new Option('Choose a saved run',''),...list.map(v=>new Option(`${v.id} · ${v.created}`,v.id)));}catch(e){q('heartError').textContent=e.message}}
q('heartLoad').onclick=async()=>{const id=q('heartRuns').value,version=++token;data=null;playing=false;time=0;last=null;q('heartRun').textContent='No run loaded';q('heartError').textContent='';render();if(!id)return;try{let r=await fetch('/api/trajectories/'+encodeURIComponent(id));if(!r.ok)throw Error('Run unavailable, incomplete or incompatible');let v=await r.json();if(version!==token)return;data=v;peaks=v.flow.map(row=>Math.max(1,...row.map(Math.abs)));offsets.fill(0);time=v.time[0];q('heartTimeline').min=time;q('heartTimeline').max=v.time.at(-1);q('heartRun').textContent='Loaded ODE run: '+id;render()}catch(e){if(version===token)q('heartError').textContent=e.message}};
q('heartRuns').onchange=()=>q('heartReset').onclick();q('heartCompartment').onchange=e=>{chosen=Number(e.target.value);render()};q('heartRefresh').onclick=refresh;q('heartReset').onclick=()=>{token++;data=null;time=0;playing=false;last=null;q('heartTimeline').min=0;q('heartTimeline').max=6;q('heartRun').textContent='No run loaded';q('heartError').textContent='';render()};q('heartPlay').onclick=()=>{playing=!playing;last=null;render()};q('heartRestart').onclick=()=>{time=data?data.time[0]:0;last=null;render()};q('heartTimeline').oninput=e=>{time=Number(e.target.value);last=null;render()};q('heartMetric').onchange=render;root.querySelectorAll('[data-heart]').forEach(el=>{const select=()=>{chosen=Number(el.dataset.heart);render()};el.onclick=select;el.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();select()}}});
function visibility(){if(document.hidden){playing=false;last=null;cancelAnimationFrame(raf);raf=0;render()}else if(!document.querySelector('#heart').hidden&&!raf){raf=requestAnimationFrame(tick)}}document.addEventListener('visibilitychange',visibility);
function tick(now){if(playing&&!document.hidden&&!document.querySelector('#heart').hidden){if(last!==null){let dt=(now-last)/1000*Number(q('heartSpeed').value),k=index();offsets=offsets.map((v,i)=>v+dt*(data?data.flow[i][k]/peaks[i]:1)*.8);time+=dt;if(time>=Number(q('heartTimeline').max)){time=Number(q('heartTimeline').max);playing=false}}if(now-painted>33){render();painted=now}}last=now;raf=document.hidden||document.querySelector('#heart').hidden?0:requestAnimationFrame(tick)}
const pageObserver=new MutationObserver(()=>{last=null;if(document.querySelector('#heart').hidden){playing=false;cancelAnimationFrame(raf);raf=0;render()}else if(!document.hidden&&!raf){raf=requestAnimationFrame(tick)}});pageObserver.observe(document.querySelector('#heart'),{attributes:true,attributeFilter:['hidden']});
window.addEventListener('pagehide',()=>{cancelAnimationFrame(raf);pageObserver.disconnect();document.removeEventListener('visibilitychange',visibility)});render();refresh();if(!document.hidden&&!document.querySelector('#heart').hidden)raf=requestAnimationFrame(tick);
})();
