/* Pure display mapping; no numerical model integration. */
(()=>{
const routes=[
 {index:0,symbol:'Q_li',from:5,to:0,name:'Pulmonary veins → left ventricle'},
 {index:1,symbol:'Q_lo',from:0,to:1,name:'Left ventricle → systemic arteries'},
 {index:2,symbol:'Q_a',from:1,to:2,name:'Systemic arteries → body → systemic veins'},
 {index:3,symbol:'Q_ri',from:2,to:3,name:'Systemic veins → right ventricle'},
 {index:4,symbol:'Q_ro',from:3,to:4,name:'Right ventricle → pulmonary arteries'},
 {index:5,symbol:'Q_pv',from:4,to:5,name:'Pulmonary arteries → lungs → pulmonary veins'}
];
const sample=(data,key,i,k)=>Number.isFinite(data?.[key]?.[i]?.[k])?data[key][i][k]:null;
function prepare(data){
 const t=data.time,valid=routes.map((_,i)=>Array.isArray(data.flow?.[i])&&data.flow[i].length===t.length&&data.flow[i].every(Number.isFinite));
 const scale=Math.max(1,...valid.map((v,i)=>v?data.flow[i].reduce((m,x)=>Math.max(m,Math.abs(x)),0):0));
 const phases=routes.map((_,i)=>{if(!valid[i])return null;const p=new Float64Array(t.length);for(let k=1;k<t.length;k++)p[k]=p[k-1]+.15*data.flow[i][k-1]/scale*(t[k]-t[k-1]);return p;});
 return {scale,valid,at(k){return {flows:routes.map((_,i)=>valid[i]?sample(data,'flow',i,k):null),phases:phases.map(p=>p?p[k]:0)};}};
}
globalThis.CVSimFlow={routes,sample,prepare,fractionRate:.15};
})();
