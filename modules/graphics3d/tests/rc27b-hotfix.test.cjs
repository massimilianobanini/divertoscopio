const test=require('node:test'),A=require('node:assert/strict'),S=require('../src/state.js'),F=require('../src/fixture.js');
const tiny={schema:1,scene:'stress-receipts',revision:'v0',scale:1.5,basis:'fixture sintetica',cells:[{at:[0,0,0],memory:false,label:'Cella',z:0}],entities:[],edges:[]};
const make=(st,i,ops=[],basis=tiny.basis)=>({schema:1,scene:st.view.scene,base:st.view.revision,revision:'v'+i,event:'e'+i,basis,ops});
const roundtrip=s=>S.Store.restore(JSON.parse(JSON.stringify(s.export())));
function same(a,b){A.deepEqual(a.export(),b.export());A.equal(a.receiptChars,b.receiptChars);}
test('D-GFX-001: old 10001 receipts recover; 9999/10000/10001 and count limit round trips, exact replay and atomic rejection',()=>{
 let st=new S.Store(tiny),first,last;for(let i=1;i<=S.MAX_RECEIPTS;i++){
  const d=make(st,i);if(i===1)first=d;last=d;A.equal(st.apply(d),true);
  if([9999,10000,10001,49999,50000].includes(i)){const restored=roundtrip(st);same(st,restored);A.equal(restored.apply(first),false);A.equal(restored.apply(d),false);st=restored;}
 }
 A.equal(st.receipts.size,S.MAX_RECEIPTS);const before=st.export();A.throws(()=>st.apply(make(st,S.MAX_RECEIPTS+1)),/Limite ricevute/);A.deepEqual(st.export(),before);A.equal(st.apply(last),false);A.throws(()=>st.apply({...first,basis:'conflict'}),/conflitto/);A.deepEqual(st.export(),before);same(roundtrip(st),st);
 const over=structuredClone(before);const d=make(st,S.MAX_RECEIPTS+1);over.view.revision=d.revision;over.receipts.push([d.event,S.canonical(d)]);A.throws(()=>S.Store.restore(over),/limite/i);
});
test('receipt character budget, no partial commit, old replays remain valid, no evictions',()=>{
 let st=new S.Store(tiny),i=0,last,first;while(true){i++;const d=make(st,i,[{collection:'cells',op:'upsert',id:'0,0,0',value:{...tiny.cells[0],label:'a'.repeat(300)}}],'b'.repeat(300));const sig=S.canonical(d);if(st.receiptChars+sig.length>S.MAX_RECEIPT_CHARS){const prev=st.export();A.throws(()=>st.apply(d),/Limite ricevute/);A.deepEqual(st.export(),prev);A.equal(st.apply(first),false);A.equal(st.apply(last),false);same(st,roundtrip(st));const over=structuredClone(prev);over.view.revision=d.revision;over.receipts.push([d.event,sig]);A.throws(()=>S.Store.restore(over),/Limite ricevute/);break;}A.equal(st.apply(d),true);first??=d;last=d;}
 A(st.receipts.size<S.MAX_RECEIPTS);A(st.receiptChars<=S.MAX_RECEIPT_CHARS);A(Buffer.byteLength(JSON.stringify(st.export()))<S.MAX_SAVE_BYTES);
});
test('malformed historical receipts, duplicate IDs, revision discontinuity and tampering reject',()=>{
 let st=new S.Store(tiny);st.apply(make(st,1));st.apply(make(st,2));const clean=st.export();const rewrite=(x,i,edit)=>{let d=JSON.parse(x.receipts[i][1]);edit(d);x.receipts[i][1]=S.canonical(d)};
 for(const mutate of [x=>rewrite(x,0,d=>d.secret='hidden'),x=>rewrite(x,0,d=>d.schema=2),x=>rewrite(x,0,d=>d.ops=[{collection:'cells',op:'upsert',id:'0,0,0',value:{...tiny.cells[0],master:true}}]),x=>rewrite(x,1,d=>d.base='unrelated'),x=>x.receipts.reverse(),x=>x.receipts.push(x.receipts[0]),x=>x.view.revision='wrong',x=>rewrite(x,0,d=>d.event='different'),x=>rewrite(x,0,d=>d.basis=3),x=>x.receipts[0][1]='null',x=>rewrite(x,0,d=>d.ops=[{collection:'cells',op:'remove',id:'bogus'}])]){const bad=structuredClone(clean);mutate(bad);A.throws(()=>S.Store.restore(bad));}
 same(st,S.Store.restore(clean));
});
test('cue-only receipt at cap remains idempotent and new cue rejected before mutation',()=>{
 let v=F.scene(),h=v.entities.find(e=>e.owned);h.type='humanoid';h.variant={species:'human',hand:'sword'};const st=new S.Store(v);let last;for(let i=0;i<S.MAX_RECEIPTS;i++){last={schema:1,scene:v.scene,base:v.revision,revision:v.revision,event:'cue-'+i,basis:v.basis,ops:[],cue:{actor:h.id,kind:'attack'}};if(st.receiptChars+S.canonical(last).length>S.MAX_RECEIPT_CHARS)break;A(st.apply(last));}
 const n={...last,event:'cue-new'},before=st.export();A.throws(()=>st.apply(n),/Limite ricevute/);A.deepEqual(st.export(),before);const old=JSON.parse(before.receipts.at(-1)[1]);A.equal(st.apply(old),false);A.equal(roundtrip(st).apply(old),false);
});
test('renderer rejects excessive shared geometry before drawing and frees new buffers, old renderer intact',()=>{
 const {Renderer,MAX_RENDER_VERTICES}=require('../src/renderer.js');let live=new Set(),draws=0,n=0;const gl=new Proxy({}, {get(t,k){if(k==='createBuffer')return()=>({id:++n});if(k==='bufferData')return()=>{};if(k==='deleteBuffer')return b=>live.delete(b);if(k==='getShaderParameter'||k==='getProgramParameter')return()=>true;if(k==='getAttribLocation')return()=>1;if(k==='getUniformLocation')return()=>({});if(k==='drawArrays')return()=>draws++;if(typeof k==='string'&&k===k.toUpperCase())return 1;return()=>({});}});
 const c={width:320,height:240,clientWidth:320,clientHeight:240,getContext:()=>gl},r=new Renderer(c);const orig=r.createMesh.bind(r);r.createMesh=d=>{let x=orig(d);live.add(x.buffer);return x;};r.update(tiny,{quality:'detail'},true);const oldCache=r.cache,oldView=r.view,oldCount=r.vertexCount,oldDraws=draws,oldLive=[...live];
 const mini={type:'humanoid',at:[0,0,0],label:'Sintetica',description:'QA',memory:false,owned:false,facing:0,offset:[0,0],state:'',variant:{species:'human',role:'guard',hand:'sword'}};const over=S.normalize({...tiny,revision:'large',entities:Array.from({length:250},(_,i)=>({...mini,id:'a'+i}))});A.throws(()=>r.update(over,{quality:'detail'},true),/Limite complessità 3D/);A.equal(r.cache,oldCache);A.equal(r.view,oldView);A.equal(r.vertexCount,oldCount);A.equal(draws,oldDraws);A.deepEqual([...live],oldLive);A(oldCount<MAX_RENDER_VERTICES);r.destroy();A.equal(live.size,0);
});
test('maximum view with long escaped labels and Unicode still fits the file ceiling',()=>{
 const label='\u0000'.repeat(300),cells=Array.from({length:2500},(_,i)=>({at:[i%50,Math.floor(i/50),0],memory:false,label,z:0}));const v=S.normalize({...tiny,basis:'界'.repeat(300),cells,entities:cells.map((c,i)=>({id:'a'+i,type:'humanoid',at:c.at,label,description:label,memory:false,owned:false,facing:0,offset:[0,0],state:'',variant:{species:'human',role:'guard',hand:'sword'}})),edges:cells.map((c,i)=>({id:'w'+i,at:c.at,dir:'N',memory:false,state:'wall'}))});const st=new S.Store(v);const text=JSON.stringify(st.export());A(Buffer.byteLength(text)<S.MAX_SAVE_BYTES-S.MAX_RECEIPT_CHARS*3-5000000);A.equal(S.Store.restore(JSON.parse(text)).view.cells.length,2500);
});
test('extreme positive scale cannot create infinite vertices or NaN camera; original state remains valid 2D',()=>{
 const CPU=require('../src/software.js');const c={width:100,height:100,clientWidth:100,clientHeight:100};c.getContext=()=>({createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),putImageData:im=>{c.frame=im.data}});const r=new CPU(c);r.update(tiny,{quality:'standard'},true);let before=r.view,cache=r.cache,cam=structuredClone(r.cam);const extreme=S.normalize({...tiny,scale:Number.MIN_VALUE,revision:'extreme',cells:[{...tiny.cells[0],z:1}]});A.throws(()=>r.update(extreme,{},true),/limite numerico 3D/);A.equal(r.view,before);A.equal(r.cache,cache);A.deepEqual(r.cam,cam);A.equal(S.Store.restore(new S.Store(extreme).export()).view.scale,Number.MIN_VALUE);A(r.groups.every(g=>g.obj.buffer.every(Number.isFinite)));r.destroy();
});
