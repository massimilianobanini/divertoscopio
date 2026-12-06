/* RC40 experimental module. Explicit modular fitted garments. A cosmetic visible surface
 * replaces covered body faces; no duplicate skin, cloth solver, tactical state or asset imports.
 * Rest-face classification remains fixed through skinning. Geometry is offset on the posed
 * indexed surface with bounded clearance, blended seams and recomputed normals. */
(function(root){'use strict';const I=typeof module==='object'?require('./indexed'):root.RC39Indexed,A=typeof module==='object'?require('./anatomy'):root.RC36Anatomy;
const PALETTE=Object.freeze({tunic:[.20,.36,.48],trousers:[.30,.26,.23],boots:[.25,.16,.11],gloves:[.25,.16,.11],belt:[.20,.12,.08],cuirass:[.55,.61,.66],bracers:[.52,.57,.60],cap:[.33,.39,.45]});for(let v of Object.values(PALETTE))Object.freeze(v);
const AMOUNT=Object.freeze({tunic:.006,trousers:.004,boots:.006,gloves:.004,belt:.009,cuirass:.014,bracers:.010,cap:.008});
const names=Object.freeze(Object.keys(PALETTE)),presets=Object.freeze({none:Object.freeze([]),traveller:Object.freeze(['tunic','trousers','boots','belt']),guard:Object.freeze(['tunic','trousers','boots','gloves','belt','cuirass','bracers','cap'])});
function equipment(input=[]){if(!Array.isArray(input)||input.length>names.length||new Set(input).size!==input.length||input.some(x=>typeof x!=='string'||!names.includes(x)))throw Error('Explicit equipment list required');return Object.freeze(names.filter(x=>input.includes(x)));}
function region([x,y,z],eq){let ax=Math.abs(x),arm=ax>.185&&z>.365&&z<.79,torso=!arm&&z>=.455&&z<.815;let has=n=>eq.includes(n);
 if(has('cap')&&z>.963)return 'cap';
 if(has('gloves')&&arm&&z<.465)return 'gloves';
 if(has('bracers')&&arm&&z>=.465&&z<.60)return 'bracers';
 if(has('boots')&&z<.135)return 'boots';
 if(has('belt')&&!arm&&z>=.49&&z<.555)return 'belt';
 if(has('cuirass')&&torso&&z>=.555&&z<.79)return 'cuirass';
 if(has('tunic')&&(torso||(arm&&z>=.565)))return 'tunic';
 if(has('trousers')&&!arm&&z>=.0&&z<.49)return 'trousers';return null;
}
function prepare(recipe={},level='high',input=[]){let eq=equipment(input),p=I.prepare(recipe,level),ref=A.cage('rest',level==='high'?1:0,true).v,labels=[],centers=[],amount=new Float64Array(p.body),counts=new Uint16Array(p.body),regions=new Map(),edges=new Map();
 for(let f=0;f<p.faceCount;f++){let ids=Array.from(p.index.subarray(f*3,f*3+3)),c=[0,1,2].map(k=>ids.reduce((s,i)=>s+ref[i][k],0)/3),label=region(c,eq);labels.push(label);centers.push(c);if(label)regions.set(label,(regions.get(label)||0)+1);for(let i of ids){amount[i]+=label?AMOUNT[label]:0;counts[i]++;}for(let j=0;j<3;j++){let a=ids[j],b=ids[(j+1)%3],key=a<b?`${a}:${b}`:`${b}:${a}`;if(!edges.has(key))edges.set(key,[]);edges.get(key).push(f);}}
 for(let i=0;i<p.body;i++){// Blend offset at seams and preserve rest floor on boot soles.
  amount[i]=amount[i]/counts[i]*Math.min(1,Math.max(0,ref[i][2]/.045))*p.r.scale;
 }
 let trim=new Uint8Array(p.faceCount);for(let fs of edges.values())if(fs.length===2&&labels[fs[0]]!==labels[fs[1]])for(let f of fs)if(labels[f])trim[f]=1;
 let colors=new Float32Array(p.faceCount*3);for(let f=0;f<p.faceCount;f++){let name=labels[f];if(!name)continue;let [x,y,z]=centers[f],base=PALETTE[name],factor=trim[f]&&level==='high'?.77:1;
  if(name==='cuirass')factor*=.92+.12*Math.cos(x*32)*Math.cos(z*21);if(name==='tunic')factor*=.94+.06*Math.cos(x*43);if(name==='belt'&&y<-.045&&Math.abs(x)<.037){base=[.76,.57,.28];factor=1;}for(let k=0;k<3;k++)colors[f*3+k]=Math.min(1,base[k]*factor);
 }
 return {p,eq,labels,amount,regions,colors};}
function workspace(g){return {g,base:I.workspace(g.p),position:new Float64Array(g.p.body*3),normal:new Float64Array(g.p.body*3),buffer:new Float32Array(g.p.index.length*9)};}
function frame(g,w,pose={},offsetFactor=1){if(!w||w.g!==g)throw Error('Garment workspace mismatch');if(!Number.isFinite(offsetFactor)||offsetFactor<0||offsetFactor>1)throw Error('Invalid fit factor');let p=g.p,f=I.frame(p,w.base,pose),v=w.position,n=w.normal,b=w.buffer;
 if(!g.eq.length){b.set(f.buffer);for(let i=0;i<p.body;i++)v.set(f.vertices.subarray(i*9,i*9+3),i*3);return {buffer:b,count:f.count,regions:g.regions,offsetFactor};}
 for(let i=0;i<p.body;i++){let j=i*9,k=i*3,d=g.amount[i]*offsetFactor;for(let a=0;a<3;a++)v[k+a]=f.vertices[j+a]+d*f.vertices[j+3+a];}
 n.fill(0);for(let t=0;t<p.faceCount*3;t+=3){let a=p.index[t]*3,c=p.index[t+1]*3,d=p.index[t+2]*3,ux=v[c]-v[a],uy=v[c+1]-v[a+1],uz=v[c+2]-v[a+2],vx=v[d]-v[a],vy=v[d+1]-v[a+1],vz=v[d+2]-v[a+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(let k of [a,c,d]){n[k]+=x;n[k+1]+=y;n[k+2]+=z;}}
 for(let i=0;i<n.length;i+=3){let l=Math.hypot(n[i],n[i+1],n[i+2])||1;n[i]/=l;n[i+1]/=l;n[i+2]/=l;}
 b.set(f.buffer);for(let t=0;t<p.faceCount*3;t++){let i=p.index[t]*3,j=t*9,face=Math.floor(t/3);for(let k=0;k<3;k++){b[j+k]=v[i+k];b[j+3+k]=n[i+k];if(g.labels[face])b[j+6+k]=g.colors[face*3+k];}}
 return {buffer:b,count:f.count,regions:g.regions,offsetFactor};}
function mesh(g,w){if(w.g!==g)throw Error('Garment workspace mismatch');return {...g.p.r.m,v:Array.from({length:g.p.body},(_,i)=>Array.from(w.position.subarray(i*3,i*3+3)))};}
// Lab-only collision gate. If relief folds, reduce it, then use zero-offset surface
// colours. Reject even that if the base pose itself is invalid. No automatic gameplay use.
function checked(g,w,pose={}){for(let factor of [1,.5,0]){let f=frame(g,w,pose,factor),m=mesh(g,w);if(A.intersections(m).count===0&&A.validate(m).degenerate===0)return f;}throw Error('Pose invalid even without garment relief');}
const api={names,presets,equipment,prepare,workspace,frame,mesh,checked};if(typeof module==='object')module.exports=api;else root.RC40Garments=api;})(typeof globalThis==='object'?globalThis:this);
