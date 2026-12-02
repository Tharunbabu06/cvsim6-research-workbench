// Separate rendering layer consumes the existing playback/selection events only.
const section=document.querySelector('#heart'),root=document.querySelector('#heartApp');
const first=root.querySelector('article'),stage=first.querySelector('.heart-stage');
const panel=document.createElement('div');panel.className='anatomy-panel';
panel.innerHTML=`<div class="anatomy-toolbar"><label>Linked view<select id="anatomyView"><option value="heart">Anatomical heart</option><option value="circulation">Whole circulation</option></select></label><label>Anatomy<select id="anatomyMode"><option value="exterior">Exterior</option><option value="cutaway">Source-geometry cutaway</option></select></label><button id="anatomyReset">Reset camera</button></div><p id="anatomyStatus" role="status">Local anatomical preview</p><div id="anatomyHost"><img id="anatomyFallback" src="/anatomy/exterior.png" alt="Static Z-Anatomy exterior preview; not interactive" hidden></div><p id="anatomyContext" class="muted">Drag to rotate · scroll/pinch to zoom · arrow keys rotate · R resets. Patient left is at viewer right in the default anterior view.</p><p class="anatomy-credit">Geometry: <a href="https://github.com/Z-Anatomy/Models-of-human-anatomy">Z-Anatomy</a> / BodyParts3D. <a href="#report=anatomy_credits">Credits, licence and extraction changes</a>.</p>`;
const hint=stage.previousElementSibling;first.insertBefore(panel,stage);stage.hidden=true;hint.hidden=true;
const details=root.querySelectorAll('article')[1];
details.insertBefore(root.querySelector('#heartRun'),details.firstChild);
details.insertBefore(root.querySelector('#heartClock'),root.querySelector('#heartValues'));
panel.after(root.querySelector('#heartTimeline'));
const assumptions=document.createElement('details');assumptions.innerHTML='<summary>Model and geometry assumptions</summary><p>Vascular compartments represent aggregate vessel groups; the displayed aorta, venae cavae and pulmonary vessels are anatomical anchors. Atria, coronary vessels and valves provide context without independent numerical states. Geometry is static: no measured wall motion, spatial blood velocity or oxygen concentration is reconstructed.</p><p>The cutaway removes anterior source geometry. Section rims remain uncapped; fine muscle detail and full vessel networks are incomplete. Colours and lighting are local illustration choices.</p>';details.append(assumptions);
// Keep the selected values alongside the viewer and the full-width graph below.
const graphs=document.createElement('article');graphs.className='heart-linked-graph';
const metric=root.querySelector('#heartMetric');graphs.append(metric.parentElement,root.querySelector('#heartGraph').parentElement);root.append(graphs);
const layout=document.createElement('div');layout.className='heart-view-layout';const canvasPanel=document.createElement('div');canvasPanel.className='heart-canvas-panel';const playback=document.createElement('aside');playback.className='heart-playback-panel';playback.innerHTML='<h2>Playback</h2>';first.prepend(layout);layout.append(canvasPanel,playback);canvasPanel.append(panel,hint,stage);playback.append(root.querySelector('#heartMode'),root.querySelector('#heartRuns').parentElement,root.querySelector('.heart-controls'),root.querySelector('#heartTimeline'),root.querySelector('#heartClock'),root.querySelector('#heartRun'),root.querySelector('#heartError'));
const empty=document.createElement('p');empty.id='heartEmptyGraph';empty.className='heart-empty-history';empty.textContent='Load a saved ODE run to inspect pressure, volume and flow histories.';graphs.append(empty);empty.hidden=!root.querySelector('#heartGraph').hidden;root.querySelector('#heartMetric').parentElement.hidden=!empty.hidden;
const q=id=>panel.querySelector('#'+id);let viewer=null,loading=false,generation=0,selected=0,failed=false;
function active(){return !section.hidden&&q('anatomyView').value==='heart'&&!document.hidden;}
async function sync(){
  const isActive=active();stage.hidden=q('anatomyView').value==='heart';q('anatomyMode').parentElement.hidden=!stage.hidden;q('anatomyReset').hidden=!stage.hidden;q('anatomyContext').hidden=!stage.hidden;if(!stage.hidden)q('anatomyStatus').textContent='Anatomical schematic / six aggregate model compartments';hint.hidden=stage.hidden;q('anatomyHost').hidden=!stage.hidden;q('anatomyMode').disabled=!stage.hidden;q('anatomyReset').disabled=!stage.hidden;
  if(!isActive){generation++;viewer?.dispose();viewer=null;return;}
  if(viewer||loading||failed)return;loading=true;const ticket=++generation;
  try{const {createViewer}=await import('./anatomy-viewer.js');if(ticket!==generation||!active())return;
    viewer=createViewer(q('anatomyHost'),{onSelect(id){const select=root.querySelector('#heartCompartment');select.value=id;select.dispatchEvent(new Event('change'));},onContext(text){q('anatomyContext').textContent=text;},onStatus(text){q('anatomyStatus').textContent=text;}});
    viewer.select(selected);viewer.load(q('anatomyMode').value);
  }catch(e){fallback();}finally{loading=false;if(active()&&!viewer&&!failed)sync();}
}
function fallback(){failed=true;viewer?.dispose();viewer=null;q('anatomyFallback').hidden=false;q('anatomyStatus').textContent='Static exterior fallback — interactive 3D unavailable. Whole circulation and recorded values remain available.';}
q('anatomyHost').addEventListener('anatomy-error',fallback);q('anatomyView').onchange=sync;q('anatomyMode').onchange=()=>viewer?.load(q('anatomyMode').value);q('anatomyReset').onclick=()=>viewer?.reset();
window.addEventListener('heart-state',e=>{selected=e.detail.chosen;viewer?.select(selected);});
new MutationObserver(sync).observe(section,{attributes:true,attributeFilter:['hidden']});document.addEventListener('visibilitychange',sync);window.addEventListener('pagehide',()=>viewer?.dispose());sync();
