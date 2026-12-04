/* Original 3D circulation layout. Cells are display glyphs, never local velocity. */
import * as THREE from 'three';
import {OrbitControls} from './vendor/three/examples/jsm/controls/OrbitControls.js';
import {GLTFLoader} from './vendor/three/examples/jsm/loaders/GLTFLoader.js';
import {compartment} from './anatomy-viewer.js';
import {portFrom,cuffGeometry,path as makePath,vesselGeometry,smooth} from './circulation-geometry.js';

const anchorResponse=await fetch('/circulation-anchors.json',{cache:'no-cache'});
if(!anchorResponse.ok)throw Error('Measured circulation anchor record unavailable');
const anchorDocument=await anchorResponse.json(),DISPLAY_HEIGHT=4.3;
const PORT_SCALE=DISPLAY_HEIGHT/anchorDocument.inspection_height;
const ports=Object.fromEntries(Object.entries(anchorDocument.ports).map(([name,record])=>[name,portFrom(record,PORT_SCALE)]));

const V=(x,y,z)=>new THREE.Vector3(x,y,z),RED=new THREE.Color('#d94f62'),BLUE=new THREE.Color('#348eb8');
const outside=p=>p.centre.clone().addScaledVector(p.normal,p.length);
const inside=p=>p.centre.clone().addScaledVector(p.normal,-.22);
const pvJoin=V(-.28,.57,-.43),cavaJoin=V(-1.82,-1.75,-.5),bodyStart=V(2.6,-1.5,.42),lungSplit=V(0,2.62,-.72);
const LV=V(.28,-.42,.38),RV=V(-.33,-.47,.34);
const POINTS=[
 [pvJoin,outside(ports.pv_left),ports.pv_left.centre,inside(ports.pv_left),V(.2,.35,.12),LV],
 [LV,V(.32,-.12,.42),inside(ports.aorta),ports.aorta.centre,outside(ports.aorta),V(.75,1.3,.05),V(2.25,.8,.42),bodyStart],
 [bodyStart,V(2.72,-2.6,.35),V(2.15,-4.05,-.15),V(0,-4.5,-.55),V(-1.8,-3.45,-.55),cavaJoin],
 [cavaJoin,outside(ports.ivc),ports.ivc.centre,inside(ports.ivc),V(-.3,-1.1,.22),RV],
 [RV,V(-.18,.02,.28),inside(ports.pulmonary),ports.pulmonary.centre,outside(ports.pulmonary),V(-.1,1.85,-.52),lungSplit],
 [lungSplit,V(-1.0,2.9,-.83),V(-.85,3.55,-.93),V(0,3.75,-.96),V(.85,3.55,-.93),V(1.0,2.9,-.83),pvJoin]
];
const NAMES=['Left ventricle','Systemic arteries','Systemic veins','Right ventricle','Pulmonary arteries','Pulmonary veins'];
const LABELS=[V(.9,-.3,1.15),V(3.0,-1.7,.75),V(-2.75,-1.9,.75),V(-1.0,-.45,1.15),V(-1.1,1.35,.75),V(1.2,1.05,.75)];
const ROUTE_RADII=[.105,.18,.145,.13,.17,.12],CELL_RADIUS=.044,CELLS=14;
class Section extends THREE.Curve{constructor(curve,a,b){super();this.curve=curve;this.a=a;this.b=b;}getPoint(t,target=new THREE.Vector3()){return this.curve.getPointAt(this.a+(this.b-this.a)*t,target);}}

export function createCirculation(host,{onSelect=()=>{},onStatus=()=>{},onError=()=>{}}={}){
 const mobile=host.clientWidth<600,points=POINTS;
 const labelAnchors=[LV,ports.aorta.centre,cavaJoin,RV,ports.pulmonary.centre,pvJoin],labelPositions=LABELS;
 const renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:'low-power'});renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.setClearColor('#f8fbfc');renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;
 const canvas=renderer.domElement;canvas.className='circulation-webgl';canvas.tabIndex=0;canvas.setAttribute('aria-label','Interactive 3D circulation. Drag to rotate; wheel or pinch to zoom. Arrow keys rotate, plus/minus zoom, R resets. Six labelled compartment buttons select recorded readings.');host.append(canvas);
 const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(40,1,.05,100),controls=new OrbitControls(camera,canvas);controls.enableDamping=false;controls.enablePan=true;controls.minDistance=2;controls.maxDistance=35;
 scene.add(new THREE.HemisphereLight(0xffffff,0x687b89,2.3));for(const p of [[-3,6,7],[5,1,4],[-2,4,-6]]){const l=new THREE.DirectionalLight(0xffffff,p[2]<0?1:2.6);l.position.set(...p);scene.add(l);}
 const overlay=document.createElement('div');overlay.className='circulation-labels';overlay.innerHTML='<svg aria-hidden="true"></svg>';host.append(overlay);const leaders=overlay.querySelector('svg');
 const descriptions=['Pumps to the body','Blood to the body','Blood from the body','Pumps to the lungs','Blood to the lungs','Blood from the lungs'],shortNames=['LV','SA','SV','RV','PA','PV'];
 const labels=NAMES.map((name,id)=>{const b=document.createElement('button');const title=document.createElement('strong');title.textContent=shortNames[id];b.append(title);b.setAttribute('aria-label',name+' — '+descriptions[id]);b.title=name+' — '+descriptions[id];b.dataset.compartment=id;b.dataset.routeColour=[0,1,5].includes(id)?'red':'blue';b.style.width='44px';b.setAttribute('aria-pressed','false');b.onclick=()=>onSelect(id);overlay.append(b);const line=document.createElementNS('http://www.w3.org/2000/svg','line');leaders.append(line);return {b,line};});
 const heading=document.createElement('div');heading.className='circulation-heading';heading.innerHTML='<strong>Heart &amp; lung blood flow</strong><span>Six CVSim-6 compartments · generic anatomy</span><div><i class="oxygen-red"></i> Oxygenated route <i class="oxygen-blue"></i> Deoxygenated route <small>Conceptual colours</small></div>';host.append(heading);
 const readout=document.createElement('div');readout.className='circulation-readout';readout.setAttribute('aria-live','off');host.append(readout);
 const curves=points.map(p=>new THREE.CatmullRomCurve3(p,false,'centripetal'));
 function nearestT(curve,point){let best=0,distance=Infinity;for(let i=0;i<=512;i++){const t=i/512,d=curve.getPointAt(t).distanceToSquared(point);if(d<distance){distance=d;best=t;}}return best;}
 const pvOuterT=nearestT(curves[0],outside(ports.pv_left)),pvInnerT=nearestT(curves[0],inside(ports.pv_left));
 function tubeRadius(route,t){if(route===0){const portRadius=ports.pv_left.radius;if(t<pvOuterT)return THREE.MathUtils.lerp(ROUTE_RADII[0],portRadius,smooth(t/pvOuterT));if(t<pvInnerT)return portRadius;return THREE.MathUtils.lerp(portRadius,ROUTE_RADII[0],smooth((t-pvInnerT)/(1-pvInnerT)));}if(route===5)return THREE.MathUtils.lerp(ROUTE_RADII[5],.105,smooth(t));return ROUTE_RADII[route];}
 const trackedGeometry=new Set(),trackedMaterials=new Set(),selectable=[],vessels=[],cells=[],arrows=[];let model=null,disposed=false,raf=0,framesDrawn=0,current=0,down=null;
 let state={mode:'illustration',playing:false,chosen:0,flows:Array(6).fill(null),phases:Array(6).fill(0),sampleIndex:0,recordedTime:0};
 const geometry=g=>(trackedGeometry.add(g),g),material=m=>(trackedMaterials.add(m),m);
 const cellGeo=geometry(new THREE.SphereGeometry(1,14,10));const a=cellGeo.attributes.position;
 for(let i=0;i<a.count;i++){const x=a.getX(i),y=a.getY(i),z=a.getZ(i),r=Math.hypot(x,z);a.setXYZ(i,x*CELL_RADIUS,y*.034*(.48+.95*r*r),z*CELL_RADIUS);}cellGeo.computeVertexNormals();
 const cellMat=material(new THREE.MeshStandardMaterial({color:'#ab263c',roughness:.38,metalness:.02}));
 function colour(i,t){if(i===2)return RED.clone().lerp(BLUE,THREE.MathUtils.smoothstep(t,.4,.66));if(i===5)return BLUE.clone().lerp(RED,THREE.MathUtils.smoothstep(t,.4,.66));return (i===0||i===1?RED:BLUE).clone();}
 const subComp=(i,t)=>i===2?(t<.6?1:2):i===5?(t<.6?4:5):[5,1,1,2,4,4][i];
 const routeObjects=[];
 curves.forEach((curve,i)=>{
  const windowed=i===2||i===5;const parts=windowed?[[0,.28,false],[.28,.68,true],[.68,1,false]]:[[0,1,false]];
  parts.forEach(([start,end,glass])=>{
   const g=geometry(vesselGeometry(curve,start,end,t=>tubeRadius(i,t),16));const uv=g.attributes.uv,col=[];
   for(let n=0;n<uv.count;n++){const c=colour(i,start+(end-start)*uv.getX(n));col.push(c.r,c.g,c.b);}g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));
   const mat=material(new THREE.MeshStandardMaterial({vertexColors:true,roughness:glass?.15:.35,transparent:glass,opacity:glass?.16:1,depthWrite:!glass,side:glass?THREE.DoubleSide:THREE.FrontSide}));
   const mesh=new THREE.Mesh(g,mat);mesh.userData.compartment=subComp(i,(start+end)/2);mesh.userData.route=i;mesh.userData.glass=glass;mesh.userData.baseOpacity=mat.opacity;scene.add(mesh);selectable.push(mesh);vessels.push(mesh);routeObjects.push(mesh);
   if(glass)for(const u of [start,end]){const ring=new THREE.Mesh(geometry(new THREE.TorusGeometry(ROUTE_RADII[i],.014,6,20)),material(new THREE.MeshStandardMaterial({color:colour(i,u),roughness:.25})));ring.position.copy(curve.getPointAt(u));ring.quaternion.setFromUnitVectors(V(0,0,1),curve.getTangentAt(u));ring.userData.route=i;ring.userData.baseOpacity=1;scene.add(ring);routeObjects.push(ring);}
  });
  const mesh=new THREE.InstancedMesh(cellGeo,cellMat,CELLS);mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);mesh.frustumCulled=false;mesh.userData.compartment=subComp(i,.5);scene.add(mesh);selectable.push(mesh);cells.push(mesh);
  const arrow=new THREE.Mesh(geometry(new THREE.ConeGeometry(.075,.24,8)),material(new THREE.MeshStandardMaterial({color:'#334e63',roughness:.4})));arrow.position.copy(curve.getPointAt(.18)).addScaledVector(curve.computeFrenetFrames(32,false).normals[6],ROUTE_RADII[i]+.08);arrow.userData.route=i;arrow.userData.baseOpacity=1;scene.add(arrow);arrows.push(arrow);routeObjects.push(arrow);
 });
 // Mesh boundary rings are measured, named source-geometry anchors. These tapered
 // sleeves are schematic joins; the source records do not establish open ostia.
 const portDefs=[['aorta',1,.18],['pulmonary',4,.17],['ivc',3,.13],['svc',2,.13],['pv_left',0,ports.pv_left.radius],['pv_right',5,ports.pv_right.radius]];
 const portMeshes=[];
 for(const [name,route,radius] of portDefs){const p=ports[name],g=geometry(cuffGeometry(p,radius)),segment=(name==='svc'||name==='ivc') ? .9 : name==='pv_right' ? .82 : name==='pv_left' ? .15 : .35,mat=material(new THREE.MeshStandardMaterial({color:colour(route,segment),roughness:.34,metalness:.01,side:THREE.DoubleSide}));const cuff=new THREE.Mesh(g,mat);cuff.userData.route=route;cuff.userData.compartment=route;cuff.userData.baseOpacity=1;scene.add(cuff);selectable.push(cuff);vessels.push(cuff);routeObjects.push(cuff);portMeshes.push(cuff);}
 function branch(pts,radius,route,tint){const c=makePath(pts),g=geometry(new THREE.TubeGeometry(c,Math.max(18,pts.length*12),radius,12,false)),mat=material(new THREE.MeshStandardMaterial({color:tint,roughness:.4})),mesh=new THREE.Mesh(g,mat);mesh.userData.route=route;mesh.userData.compartment=route;mesh.userData.staticBranch=true;mesh.userData.baseOpacity=1;scene.add(mesh);selectable.push(mesh);vessels.push(mesh);routeObjects.push(mesh);return mesh;}
 // Shared-flow branching is anatomical context; branches do not imply measured splits.
 branch([lungSplit,V(-1.05,2.95,-.84),V(-.82,3.42,-.9)],.075,4,'#3f8eb4');
 branch([lungSplit,V(1.05,2.95,-.84),V(.82,3.42,-.9)],.075,4,'#3f8eb4');
 branch([V(-.82,3.42,-.9),V(-.3,3.58,-.92),pvJoin],.055,5,'#ad5261');
 branch([V(.82,3.42,-.9),V(.3,3.58,-.92),pvJoin],.055,5,'#ad5261');
 branch([cavaJoin,V(-1.35,-.8,-.46),outside(ports.svc),ports.svc.centre,inside(ports.svc)],.13,2,'#3988ad');
 branch([pvJoin,outside(ports.pv_right),ports.pv_right.centre,inside(ports.pv_right)],ports.pv_right.radius,5,'#a94f61');
 branch([V(2.15,-4.05,-.15),V(1.35,-4.12,-.1),V(.55,-4.13,-.08)],.045,1,'#ca4b5d');
 branch([V(-.55,-4.13,-.08),V(-1.25,-3.98,-.14),V(-1.8,-3.45,-.55)],.045,2,'#3988ad');
 for(const dy of [-.07,0,.07])branch([V(.5,-4.13+dy,-.07),V(.18,-4.2+dy,.02),V(-.18,-4.2+dy,.02),V(-.5,-4.13+dy,-.07)],.014,2,'#b57d8d');
 // Smooth schematic lungs and airway are visual context, not atlas-derived organs.
 const lung=new THREE.Shape();lung.moveTo(0,.9);lung.bezierCurveTo(-.25,1.08,-.58,.84,-.73,.48);lung.bezierCurveTo(-.95,.05,-.92,-.55,-.72,-.85);lung.bezierCurveTo(-.4,-1.02,.15,-.92,.28,-.7);lung.bezierCurveTo(.36,-.4,.14,-.03,.08,.35);lung.bezierCurveTo(.04,.58,.18,.8,0,.9);
 const outline=lung.getSpacedPoints(56).slice(0,-1),lungVertices=[],lungIndices=[],rings=18;
 for(let j=0;j<=rings;j++){const angle=Math.PI*j/rings,r=Math.max(.0001,Math.sin(angle));for(const p of outline)lungVertices.push(-.25+(p.x+.25)*r,p.y*r,.4*Math.cos(angle));}
 for(let j=0;j<rings;j++)for(let i=0;i<outline.length;i++){const a=j*outline.length+i,b=j*outline.length+(i+1)%outline.length,c=a+outline.length,d=b+outline.length;lungIndices.push(a,c,b,b,c,d);}
 const lungGeo=geometry(new THREE.BufferGeometry());lungGeo.setAttribute('position',new THREE.Float32BufferAttribute(lungVertices,3));lungGeo.setIndex(lungIndices);lungGeo.computeVertexNormals();
 for(const side of [-1,1]){const organ=new THREE.Mesh(lungGeo,material(new THREE.MeshStandardMaterial({color:side===-1?'#c98691':'#d999a1',roughness:.65})));organ.position.set(side*.62,3.35,-.8);organ.scale.x=side===-1?1:-1;scene.add(organ);}
 const airwayMaterial=material(new THREE.MeshStandardMaterial({color:'#e6d7cd',roughness:.7}));
 for(const p of [[[0,4.7,-.02],[0,4.1,.03]],[[0,4.1,.03],[-.5,3.65,.05],[-1.1,3.25,.05]],[[0,4.1,.03],[.5,3.65,.05],[1.1,3.25,.05]]]){const curve=new THREE.CatmullRomCurve3(p.map(v=>V(...v)));scene.add(new THREE.Mesh(geometry(new THREE.TubeGeometry(curve,20,.055,8,false)),airwayMaterial));}
 const bodyShape=new THREE.Shape();bodyShape.moveTo(-1.3,-.24);bodyShape.lineTo(1.3,-.24);bodyShape.quadraticCurveTo(1.55,-.24,1.55,0);bodyShape.quadraticCurveTo(1.55,.24,1.3,.24);bodyShape.lineTo(-1.3,.24);bodyShape.quadraticCurveTo(-1.55,.24,-1.55,0);bodyShape.quadraticCurveTo(-1.55,-.24,-1.3,-.24);
 const bodyPlate=new THREE.Mesh(geometry(new THREE.ExtrudeGeometry(bodyShape,{depth:.12,bevelEnabled:true,bevelSegments:3,bevelSize:.04,bevelThickness:.04,curveSegments:12})),material(new THREE.MeshStandardMaterial({color:'#e2ecef',roughness:.8})));bodyPlate.position.set(0,-4.05,-.4);scene.add(bodyPlate);
 const contextLabels=[['BODY CIRCULATION',V(0,-3.9,-.15)],['LUNGS · schematic context',V(0,2.05,1)],['HEART',V(0,-1.95,.5)]];
 const captions=contextLabels.map(([text,point])=>{const el=document.createElement('span');el.className='circulation-context';el.textContent=text;overlay.append(el);return {el,point};});
 const dummy=new THREE.Object3D(),tmp=new THREE.Vector3();const frames=curves.map(c=>c.computeFrenetFrames(128,false));
 let routeFocus='all';
 function routeEnabled(i){return routeFocus==='all'||(routeFocus==='body'&&[1,2,3].includes(i))||(routeFocus==='lungs'&&[0,4,5].includes(i));}
 function applyRouteFocus(){for(const o of routeObjects){const active=routeEnabled(o.userData.route),transparent=o.userData.glass||!active;if(o.material.transparent!==transparent){o.material.transparent=transparent;o.material.needsUpdate=true;}o.material.opacity=active?o.userData.baseOpacity??1:.12;o.material.depthWrite=active&&!o.userData.glass;}cells.forEach((m,i)=>m.visible=routeEnabled(i)&&!(state.mode==='ode'&&!Number.isFinite(state.flows?.[i])));arrows.forEach((a,i)=>{const q=state.mode==='ode'?state.flows?.[i]:1;a.visible=routeEnabled(i)&&Number.isFinite(q)&&Math.abs(q)>1e-10;});canvas.dataset.route=routeFocus;invalidate();}
 function positionCells(){curves.forEach((curve,i)=>{
  const missing=state.mode==='ode'&&!Number.isFinite(state.flows?.[i]);cells[i].visible=routeEnabled(i)&&!missing;
  const flow=state.mode==='ode'?state.flows?.[i]:1;arrows[i].visible=routeEnabled(i)&&Number.isFinite(flow)&&Math.abs(flow)>1e-10;arrows[i].quaternion.setFromUnitVectors(V(0,1,0),curve.getTangentAt(.18).multiplyScalar(flow<0?-1:1));
  for(let n=0;n<CELLS;n++){const u=THREE.MathUtils.euclideanModulo(n/CELLS+(state.phases?.[i]||0),1),f=Math.min(128,Math.round(u*128)),angle=n*2.399963;
   dummy.position.copy(curve.getPointAt(u)).addScaledVector(frames[i].normals[f],.023*Math.cos(angle)).addScaledVector(frames[i].binormals[f],.023*Math.sin(angle));
   dummy.quaternion.setFromUnitVectors(V(0,1,0),curve.getTangentAt(u));dummy.rotateY(n*.73);dummy.updateMatrix();cells[i].setMatrixAt(n,dummy.matrix);
  }cells[i].instanceMatrix.needsUpdate=true;
 });}
 function labelLayout(){
  const rect=host.getBoundingClientRect(),occupied=[];leaders.setAttribute('viewBox',`0 0 ${rect.width} ${rect.height}`);
  for(const id of [1,2,4,5,0,3]){const {b,line}=labels[id],p=labelPositions[id].clone().project(camera),anchor=labelAnchors[id].clone().project(camera),w=b.offsetWidth||120,h=b.offsetHeight||28;let x=(p.x+1)*rect.width/2-w/2,y=(1-p.y)*rect.height/2-h/2;
   const outside=anchor.z>1||anchor.z< -1||Math.abs(anchor.x)>1.12||Math.abs(anchor.y)>1.12;b.hidden=outside;line.style.display=outside?'none':'';if(outside)continue;
   const base=y;for(let n=0;n<18;n++){y=THREE.MathUtils.clamp(base+(n?Math.ceil(n/2)*(n%2?1:-1)*34:0),8,rect.height-h-52);x=THREE.MathUtils.clamp(x,5,rect.width-w-5);if(!occupied.some(r=>x<r.x+r.w+4&&x+w+4>r.x&&y<r.y+r.h+3&&y+h+3>r.y))break;}
   occupied.push({x,y,w,h});b.style.left=x+'px';b.style.top=y+'px';line.setAttribute('x1',(anchor.x+1)*rect.width/2);line.setAttribute('y1',(1-anchor.y)*rect.height/2);line.setAttribute('x2',x+w/2);line.setAttribute('y2',y+h/2);
  }
  for(const {el,point} of captions){tmp.copy(point).project(camera);el.hidden=Math.abs(tmp.x)>1||Math.abs(tmp.y)>1||Math.abs(tmp.z)>1;el.style.left=THREE.MathUtils.clamp((tmp.x+1)*rect.width/2,80,rect.width-80)+'px';el.style.top=THREE.MathUtils.clamp((1-tmp.y)*rect.height/2,10,rect.height-45)+'px';}
 }
 function draw(){raf=0;if(disposed||document.hidden)return;controls.update();labelLayout();renderer.render(scene,camera);framesDrawn++;canvas.dataset.triangles=renderer.info.render.triangles;canvas.dataset.calls=renderer.info.render.calls;}
 function invalidate(){if(!disposed&&!raf&&!document.hidden)raf=requestAnimationFrame(draw);}
 function resize(){const r=host.getBoundingClientRect();if(!r.width||!r.height)return;renderer.setSize(r.width,r.height);camera.aspect=r.width/r.height;camera.updateProjectionMatrix();reset();invalidate();}
 const observer=new ResizeObserver(resize);observer.observe(host);
 function focus(which){let target=V(0,.2,0),distance=Math.max(16.2,(mobile?10:13)/camera.aspect);if(which==='body'){target=V(0,-3.2,0);distance=Math.max(8,6.6/camera.aspect);}if(which==='lungs'){target=V(0,3.1,-.3);distance=Math.max(8,6.6/camera.aspect);}if(which==='connections'){target=V(-.05,.05,0);distance=Math.max(mobile?8.5:9.5,(mobile?5.8:8.5)/camera.aspect);}if(which==='side'){target=V(0,.05,0);distance=Math.max(8,7.2/camera.aspect);}if(which==='window'){target=curves[2].getPointAt(.46);distance=2.4;}
  const view=which==='side'?V(distance*1.18,distance*.18,distance*.12):V(which==='window'?.2:distance*.16,which==='window'?.55:distance*.2,distance);controls.target.copy(target);camera.position.copy(target).add(view);camera.lookAt(target);controls.update();canvas.dataset.focus=which;host.dataset.focus=which;invalidate();
 }
 function reset(){routeFocus='all';applyRouteFocus();focus('all');}
 function select(id){current=id;labels.forEach(({b},i)=>b.setAttribute('aria-pressed',String(id===i)));for(const mesh of selectable){if(mesh.isInstancedMesh)continue;mesh.material.emissive?.set(mesh.userData.compartment===id?'#6b4d12':'#000000');mesh.material.emissiveIntensity=.22;}model?.traverse(o=>{if(o.isMesh)o.material.emissive.set(compartment(o.userData.sourceName)===id?'#59391b':'#000000');});canvas.dataset.compartment=id;invalidate();}
 function update(value){state=value;positionCells();select(value.chosen??current);canvas.dataset.mode=value.mode;canvas.dataset.sample=value.sampleIndex;canvas.dataset.time=value.recordedTime;canvas.dataset.flows=JSON.stringify(value.flows);canvas.dataset.phases=JSON.stringify(value.phases);readout.textContent=value.mode==='ode'?`CVSim-6 playback · ${value.recordedTime.toFixed(3)} s · ${value.playing?'Playing':'Paused'}`:`Illustration · no simulation loaded · ${value.playing?'Demonstration animation':'Paused'}`;invalidate();}
 const ray=new THREE.Raycaster(),point=new THREE.Vector2();
 const pointerdown=e=>{down=[e.clientX,e.clientY];};
 const pointerup=e=>{if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>5)return;const r=canvas.getBoundingClientRect();point.set((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1);ray.setFromCamera(point,camera);const hit=ray.intersectObjects(selectable,true).find(h=>h.object.visible&&h.object.userData.compartment!=null);if(hit)onSelect(hit.object.userData.compartment);};
 const rotate=sign=>{const v=camera.position.clone().sub(controls.target).applyAxisAngle(V(0,1,0),sign*.25);camera.position.copy(controls.target).add(v);controls.update();invalidate();};
 const keydown=e=>{if(e.key.toLowerCase()==='r')reset();else if(e.key==='ArrowLeft'||e.key==='ArrowRight')rotate(e.key==='ArrowLeft'?-1:1);else if(e.key==='ArrowUp'||e.key==='ArrowDown'){const v=camera.position.clone().sub(controls.target).applyAxisAngle(V(1,0,0),e.key==='ArrowUp'?.12:-.12);camera.position.copy(controls.target).add(v);controls.update();invalidate();}else if(['+','=','-'].includes(e.key)){const v=camera.position.clone().sub(controls.target).multiplyScalar(e.key==='-'?1.1:.9).clampLength(2,35);camera.position.copy(controls.target).add(v);controls.update();invalidate();}else return;e.preventDefault();};
 const lost=e=>{e.preventDefault();if(!disposed)onError('WebGL context unavailable');};
 canvas.addEventListener('pointerdown',pointerdown);canvas.addEventListener('pointerup',pointerup);canvas.addEventListener('keydown',keydown);canvas.addEventListener('webglcontextlost',lost);controls.addEventListener('change',invalidate);
 canvas.__circulationDebug=()=>{let deviation=0,wireframeObjects=0;scene.traverse(o=>{if(o.isMesh&&o.material?.wireframe)wireframeObjects++;});cells.forEach((mesh,i)=>{for(let n=0;n<CELLS;n++){const u=THREE.MathUtils.euclideanModulo(n/CELLS+(state.phases?.[i]||0),1),array=mesh.instanceMatrix.array;deviation=Math.max(deviation,V(array[n*16+12],array[n*16+13],array[n*16+14]).distanceTo(curves[i].getPointAt(u)));}});const gl=renderer.getContext(),ext=gl.getExtension('WEBGL_debug_renderer_info');return {framesDrawn,wireframeObjects,cells:CELLS*6,transparentSections:2,routeDepths:points.map(p=>Math.max(...p.map(v=>v.z))-Math.min(...p.map(v=>v.z))),maximumCellRadialExtent:deviation+CELL_RADIUS,vesselRadii:ROUTE_RADII,visiblePaths:cells.map(m=>m.visible),routeFocus,routeOpacity:ROUTE_RADII.map((_,i)=>routeObjects.filter(o=>o.userData.route===i).map(o=>o.material.opacity)),ports:Object.fromEntries(Object.entries(ports).map(([k,p])=>[k,{centre:p.centre.toArray(),normal:p.normal.toArray(),outset:p.outset.toArray()}])),camera:camera.matrixWorld.elements.slice(),flows:state.flows,phases:state.phases,drawCalls:renderer.info.render.calls,triangles:renderer.info.render.triangles,renderer:gl.getParameter(ext?ext.UNMASKED_RENDERER_WEBGL:gl.RENDERER)};};
 positionCells();reset();resize();onStatus('Loading credited anatomical heart for the 3D circulation…');
 new GLTFLoader().loadAsync('/anatomy/exterior.glb').then(gltf=>{
  if(disposed){gltf.scene.traverse(o=>{if(o.isMesh){o.geometry.dispose();o.material.dispose();}});return;}
  model=gltf.scene;const box=new THREE.Box3().setFromObject(model),centre=box.getCenter(new THREE.Vector3()),size=box.getSize(new THREE.Vector3()),modelScale=DISPLAY_HEIGHT/size.y;model.position.copy(centre).multiplyScalar(-modelScale);model.scale.setScalar(modelScale);scene.add(model);
  const originalMaterials=new Set(),replacedMeshes=new Set(anchorDocument.whole_view_hidden_meshes);model.traverse(o=>{if(!o.isMesh)return;geometry(o.geometry);originalMaterials.add(o.material);o.material=material(o.material.clone());o.material.roughness=.55;o.userData.sourceName=o.userData.name||o.name;o.userData.compartment=compartment(o.userData.sourceName);if(replacedMeshes.has(o.userData.sourceName)){o.visible=false;return;}selectable.push(o);});originalMaterials.forEach(m=>m.dispose());
  canvas.dataset.loaded='true';canvas.dataset.assetHeight=size.y;canvas.dataset.assetCentre=centre.toArray().join(',');canvas.dataset.alignedCentre=centre.clone().multiplyScalar(modelScale).add(model.position).toArray().join(',');canvas.dataset.modelScale=modelScale;canvas.dataset.replacedMeshes=anchorDocument.whole_view_hidden_meshes.join('|');select(current);applyRouteFocus();onStatus('Named source boundary rings with tapered schematic joins; openings are not verified ostia.');invalidate();
 }).catch(()=>{if(!disposed)onError('Anatomical asset unavailable');});
 return {update,select,reset,focus,rotate,route(which){routeFocus=which==='body'||which==='lungs'?which:'all';applyRouteFocus();},dispose(){if(disposed)return;disposed=true;cancelAnimationFrame(raf);observer.disconnect();controls.dispose();canvas.removeEventListener('pointerdown',pointerdown);canvas.removeEventListener('pointerup',pointerup);canvas.removeEventListener('keydown',keydown);canvas.removeEventListener('webglcontextlost',lost);trackedGeometry.forEach(g=>g.dispose());trackedMaterials.forEach(m=>m.dispose());cells.forEach(m=>m.dispose());renderer.dispose();renderer.forceContextLoss();canvas.remove();overlay.remove();readout.remove();heading.remove();}};
}
