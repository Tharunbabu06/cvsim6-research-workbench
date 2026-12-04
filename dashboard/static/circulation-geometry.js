/* Display geometry only: measured source rings and illustrative vessel surfaces. */
import * as T from 'three';
export const vec=a=>new T.Vector3(...a);
export const smooth=t=>t*t*(3-2*t);
export function portFrom(record,scale,origin=[0,0,0],length=.397){
 const shift=vec(origin),centre=vec(record.centre).sub(shift).multiplyScalar(scale),normal=vec(record.outward_normal).normalize();
 return {name:record.source_mesh,centre,normal,radius:record.radius*scale,
   ring:record.ring.map(p=>vec(p).sub(shift).multiplyScalar(scale)),
   length:length*scale,outset:centre.clone().addScaledVector(normal,length*scale)};
}
export function vesselGeometry(curve,start,end,radius,radial=14){
 class Part extends T.Curve{getPoint(t,target=new T.Vector3()){return curve.getPointAt(start+(end-start)*t,target);}}
 const segments=Math.max(12,Math.ceil((end-start)*80)),part=new Part(),g=new T.TubeGeometry(part,segments,1,radial,false),p=g.attributes.position;
 for(let i=0;i<=segments;i++){const u=i/segments,c=part.getPointAt(u),r=radius(start+(end-start)*u);for(let j=0;j<=radial;j++){const k=i*(radial+1)+j;const v=new T.Vector3().fromBufferAttribute(p,k).sub(c).multiplyScalar(r).add(c);p.setXYZ(k,v.x,v.y,v.z);}}
 g.computeVertexNormals();return g;
}
export function cuffGeometry(port,targetRadius=.17){
 const positions=[],indices=[],n=port.ring.length*4,steps=10;
 let x=port.ring[0].clone().sub(port.centre);x.addScaledVector(port.normal,-x.dot(port.normal)).normalize();const y=new T.Vector3().crossVectors(port.normal,x).normalize();
 let sign=1;if(port.ring[1].clone().sub(port.centre).dot(y)<0)sign=-1;
 for(let j=0;j<=steps;j++){
  const t=j/steps,blend=smooth(t),c=port.centre.clone().addScaledVector(port.normal,(-.025+.397*t)*(port.length/.397));
  for(let i=0;i<n;i++){const f=i/4,a=Math.floor(f),b=(a+1)%port.ring.length,native=port.ring[a].clone().lerp(port.ring[b],f-a).sub(port.centre);
   const angle=sign*i/n*Math.PI*2,circle=x.clone().multiplyScalar(Math.cos(angle)*targetRadius).addScaledVector(y,Math.sin(angle)*targetRadius);
   const p=c.clone().add(native.lerp(circle,blend));positions.push(p.x,p.y,p.z);
  }
 }
 for(let j=0;j<steps;j++)for(let i=0;i<n;i++){const a=j*n+i,b=j*n+(i+1)%n,c=a+n,d=b+n;indices.push(a,c,b,b,c,d);}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(positions,3));g.setIndex(indices);g.computeVertexNormals();return g;
}
export function path(points){return new T.CatmullRomCurve3(points.map(p=>p.isVector3?p.clone():vec(p)),false,'centripetal');}
