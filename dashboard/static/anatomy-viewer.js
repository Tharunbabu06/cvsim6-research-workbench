/* Local Z-Anatomy geometry viewer. No scientific calculation or wall deformation. */
import * as THREE from 'three';
import {OrbitControls} from './vendor/three/examples/jsm/controls/OrbitControls.js';
import {GLTFLoader} from './vendor/three/examples/jsm/loaders/GLTFLoader.js';

export function compartment(name){
  if(name==='Left ventricle')return 0;
  if(name==='Right ventricle')return 3;
  if(['Aortic arch','Ascending aorta'].includes(name))return 1;
  if(['Superior vena cava','Inferior vena cava (thoracic part)'].includes(name))return 2;
  if(['Pulmonary trunk','Bifurcation of pulmonary trunk','Left pulmonary artery','Right pulmonary artery'].includes(name))return 4;
  if(/^(Left|Right) (inferior|superior) pulmonary vein$/.test(name))return 5;
  return null; // Atria, valves, coronary vessels: anatomical context, no invented state.
}

export function createViewer(host,{onSelect=()=>{},onContext=()=>{},onStatus=()=>{}}={}){
  const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false,powerPreference:'low-power'});
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.setClearColor('#edf1f2');
  renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure=1.05;host.append(renderer.domElement);
  const canvas=renderer.domElement;canvas.tabIndex=0;canvas.setAttribute('aria-label','Anatomical heart. Drag to rotate, wheel or pinch to zoom; arrow keys rotate, plus/minus zoom, R resets. Select model compartments using the adjacent selector.');
  const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(35,1,.01,100);
  const controls=new OrbitControls(camera,canvas);controls.enableDamping=!matchMedia('(prefers-reduced-motion: reduce)').matches;
  controls.minDistance=2;controls.maxDistance=12;controls.enablePan=false;
  scene.add(new THREE.HemisphereLight(0xffffff,0x66545d,2.2));
  for(const [x,y,z,power] of [[-3,4,5,3.2],[4,1,3,1.3],[0,3,-4,2]]){
    const light=new THREE.DirectionalLight(0xffffff,power);light.position.set(x,y,z);scene.add(light);
  }
  let model=null,disposed=false,generation=0,raf=0,current=0,selectedModel=null,mode='exterior',down=null;
  const ray=new THREE.Raycaster(),point=new THREE.Vector2();
  function draw(){raf=0;if(disposed||document.hidden)return;controls.update();renderer.render(scene,camera);canvas.dataset.triangles=renderer.info.render.triangles;canvas.dataset.calls=renderer.info.render.calls;}
  function invalidate(){if(!disposed&&!raf&&!document.hidden)raf=requestAnimationFrame(draw);}
  controls.addEventListener('change',invalidate);
  function resize(){const r=host.getBoundingClientRect();if(!r.width||!r.height)return;renderer.setSize(r.width,r.height);camera.aspect=r.width/r.height;camera.updateProjectionMatrix();invalidate();}
  const observer=new ResizeObserver(resize);observer.observe(host);
  function reset(){camera.position.set(.22,.18,4.3);controls.target.set(0,0,0);controls.update();invalidate();}
  function select(index){if(index===current&&selectedModel===model)return;current=index;selectedModel=model;canvas.dataset.compartment=String(index);model?.traverse(o=>{if(!o.isMesh)return;const selected=compartment(o.userData.sourceName)===current;o.material.emissive.set(selected?'#59391b':'#000000');o.material.emissiveIntensity=selected?.24:0;});invalidate();}
  function disposeModel(root){root?.traverse(o=>{if(o.isMesh){o.geometry.dispose();o.material.dispose();}});}
  async function load(view){
    mode=view;const ticket=++generation;canvas.dataset.loaded='false';onStatus('Loading local '+view+' geometry…');
    try{
      const gltf=await new GLTFLoader().loadAsync('/anatomy/'+view+'.glb');
      if(disposed||ticket!==generation){disposeModel(gltf.scene);return;}
      if(model){scene.remove(model);disposeModel(model);}model=gltf.scene;
      const box=new THREE.Box3().setFromObject(model),centre=box.getCenter(new THREE.Vector3());
      model.position.sub(centre);model.scale.setScalar(10);
      // Preserve source surfaces and normals. No clipping transparency or invented caps.
      model.traverse(o=>{if(o.isMesh){o.userData.sourceName=o.userData.name||o.name;o.material=o.material.clone();o.material.side=THREE.DoubleSide;o.material.roughness=.5;}});
      scene.add(model);select(current);canvas.dataset.loaded='true';canvas.dataset.view=view;
      onStatus(view==='cutaway'?'Source-geometry cutaway · open section edges; no invented anatomy.':'Source exterior · generic anatomy, not a patient reconstruction.');invalidate();
    }catch(error){if(!disposed&&ticket===generation){canvas.dataset.loaded='error';onStatus('3D asset unavailable. Static exterior fallback shown.');host.dispatchEvent(new CustomEvent('anatomy-error'));}}
  }
  const pointerdown=e=>{down=[e.clientX,e.clientY]};
  const pointerup=e=>{if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>5||!model)return;const r=canvas.getBoundingClientRect();point.set((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1);ray.setFromCamera(point,camera);const hit=ray.intersectObject(model,true)[0];if(!hit)return;const id=compartment(hit.object.userData.sourceName);if(id===null)onContext(hit.object.userData.sourceName+' — anatomical context only; no independent CVSim-6 values.');else onSelect(id);};
  const keydown=e=>{if(e.key.toLowerCase()==='r')reset();else if(['+','=','-'].includes(e.key)){camera.position.multiplyScalar(e.key==='-'?1.1:.9);camera.position.clampLength(2,12);controls.update();}else if(e.key.startsWith('Arrow')){const v=camera.position.clone().sub(controls.target);const axis=new THREE.Vector3(...(e.key==='ArrowUp'||e.key==='ArrowDown'?[1,0,0]:[0,1,0]));v.applyAxisAngle(axis,(e.key==='ArrowLeft'||e.key==='ArrowUp'?1:-1)*.12);camera.position.copy(controls.target).add(v);controls.update();}else return;e.preventDefault();invalidate();};
  const visibility=()=>{if(document.hidden){cancelAnimationFrame(raf);raf=0;}else invalidate();};
  canvas.addEventListener('pointerdown',pointerdown);canvas.addEventListener('pointerup',pointerup);canvas.addEventListener('keydown',keydown);document.addEventListener('visibilitychange',visibility);
  reset();resize();
  return {load,select,reset,dispose(){disposed=true;generation++;cancelAnimationFrame(raf);observer.disconnect();controls.dispose();disposeModel(model);renderer.dispose();renderer.forceContextLoss();canvas.remove();document.removeEventListener('visibilitychange',visibility);}};
}
