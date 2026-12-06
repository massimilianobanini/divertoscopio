/* Private RC66-B. Compile original procedural poses for a single authorized event. */
'use strict';
const fs=require('fs'),path=require('path');
const G=path.resolve(__dirname,'..');
const S=require(G+'/src/state.js'),A=require(G+'/assets/3d/library.js'),P=require(G+'/chat-native/scene_assets.cjs');
function compile(before,delta){
 before=S.normalize(before);let st=new S.Store(before);if(!st.apply(delta))throw Error('Evento duplicato');let next=st.view;
 let m=delta.motion==='step'?S.stepMotion(before,next):delta.motion==='ramp'?S.rampMotion(before,next):null;
 let kind=delta.cue?.kind??(m&&delta.motion==='step'?'walk':null),actor=delta.cue?.actor??m?.actor;
 if(!kind)return null;let e=next.entities.find(q=>q.id===actor),prev=before.entities.find(q=>q.id===actor);
 // Restrict first candidate to standing humanoids, one cell, unchanged appearance.
 if(!e||!prev||e.type!=='humanoid'||e.memory||prev.memory||e.footprint||prev.footprint||!['standing',undefined].includes(e.variant.pose)||S.canonical(e.variant)!==S.canonical(prev.variant)||e.facing!==prev.facing)return null;
 const phases=kind==='walk'?[16,19,22,25,28,31,34,37,40]:[8,9,10,11,12,13,14,15];
 const local={...e,at:[0,0,0],offset:[0,0],z:0,memory:false};let opts={scale:next.scale,z:new Map(),style:'stone',quality:'detail',grid:false,lighting:true,previewActor:e.id};
 let frames=phases.map((phase,i)=>{let variant=kind==='cast'&&i!==0&&i!==phases.length-1?{...local.variant,pose:'casting'}:local.variant;return P.pack(A.asset({...local,variant},{...opts,previewPhase:phase}).data)});
 let bytes=frames.reduce((n,f)=>n+f.b64.length,0);if(bytes>80000||frames.reduce((n,f)=>n+f.triangles,0)>60000)throw Error('Budget animazione');
 return {scene:next.scene,base:delta.base,revision:next.revision,event:delta.event,actor,kind,frames};
}
if(require.main===module)process.stdout.write(JSON.stringify(compile(...JSON.parse(fs.readFileSync(0,'utf8')))));module.exports={compile};
