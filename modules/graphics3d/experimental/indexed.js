/* RC39 experimental module: original indexed skinning, reusable per-actor workspaces.
 * CPU adapter expands only at the existing renderer boundary. No game state. */
(function(root){'use strict';const R=typeof module==='object'?require('./rig'):root.RC38Rig,M=typeof module==='object'?require('./morph'):root.RC37Morph;
function prepare(recipe={},level='high'){
 if(!['high','low'].includes(level))throw Error('Invalid LOD');const r=R.bind(recipe,level==='high'?1:0),body=r.m.v.length,verts=r.m.v.concat(...r.layers.map(l=>l.v)),positions=new Float64Array(verts.flat()),indices=[],faceCount=r.m.f.length;
 for(let f of r.m.f)indices.push(...f);let off=body;for(let l of r.layers){for(let f of l.f)indices.push(...f.map(i=>i+off));off+=l.v.length;}
 if(verts.length>65535)throw Error('Index budget');let index=new Uint16Array(indices),bone=new Uint8Array(verts.length*4),weight=new Float64Array(verts.length*4),color=new Float32Array(verts.length*3);for(let i=0;i<verts.length;i++){let w=i<body?r.weights[i]:[[r.id.head,1]];w.forEach(([b,v],j)=>{bone[i*4+j]=b;weight[i*4+j]=v;});}
 let seen=new Uint8Array(verts.length);index.forEach((v,i)=>{for(let k=0;k<3;k++){let c=r.base[i*9+6+k];if(seen[v]&&color[v*3+k]!==c)throw Error('Color seam requires separate index');color[v*3+k]=c;}seen[v]=1;});
 return {r,level,body,faceCount,positions,index,bone,weight,color};
}
function workspace(p){let n=p.positions.length;return {p,position:new Float64Array(n),normal:new Float64Array(n),mat:new Float64Array(p.r.bones.length*12),vertices:new Float32Array(n*3),buffer:new Float32Array(p.index.length*9)};}
function frame(p,w,pose={},expand=true){if(!w||w.p!==p)throw Error('Workspace mismatch');let r=p.r,t=R.transforms(r,pose),{position:v,normal:n,mat,vertices:o,buffer:b}=w;for(let i=0;i<t.length;i++){let a=t[i].rotation,x=r.bones[i].pivot,g=t[i].pivot,k=12*i;for(let j=0;j<3;j++){let l=j*3;mat[k+j*4]=a[l];mat[k+j*4+1]=a[l+1];mat[k+j*4+2]=a[l+2];mat[k+j*4+3]=g[j]-a[l]*x[0]-a[l+1]*x[1]-a[l+2]*x[2];}}
 for(let i=0;i<v.length/3;i++){let k=i*3,x=p.positions[k],y=p.positions[k+1],z=p.positions[k+2],X=0,Y=0,Z=0;for(let j=0;j<4;j++){let f=p.weight[i*4+j];if(!f)continue;let a=p.bone[i*4+j]*12;X+=f*(mat[a]*x+mat[a+1]*y+mat[a+2]*z+mat[a+3]);Y+=f*(mat[a+4]*x+mat[a+5]*y+mat[a+6]*z+mat[a+7]);Z+=f*(mat[a+8]*x+mat[a+9]*y+mat[a+10]*z+mat[a+11]);}v[k]=X;v[k+1]=Y;v[k+2]=Z;}
 n.fill(0);for(let i=0;i<p.faceCount*3;i+=3){let a=p.index[i]*3,b=p.index[i+1]*3,c=p.index[i+2]*3,ux=v[b]-v[a],uy=v[b+1]-v[a+1],uz=v[b+2]-v[a+2],wx=v[c]-v[a],wy=v[c+1]-v[a+1],wz=v[c+2]-v[a+2],x=uy*wz-uz*wy,y=uz*wx-ux*wz,z=ux*wy-uy*wx; n[a]+=x;n[a+1]+=y;n[a+2]+=z;n[b]+=x;n[b+1]+=y;n[b+2]+=z;n[c]+=x;n[c+1]+=y;n[c+2]+=z;}
 let head=t[r.id.head].rotation;for(let i=0;i<v.length/3;i++){let k=i*3,j=i*9,l=Math.hypot(n[k],n[k+1],n[k+2])||1;o[j]=v[k]*r.scale;o[j+1]=v[k+1]*r.scale;o[j+2]=(v[k+2]-r.min)*r.scale;o[j+3]=i<p.body?n[k]/l:-head[1];o[j+4]=i<p.body?n[k+1]/l:-head[4];o[j+5]=i<p.body?n[k+2]/l:-head[7];o[j+6]=p.color[k];o[j+7]=p.color[k+1];o[j+8]=p.color[k+2];}
 if(expand)for(let i=0;i<p.index.length;i++){let j=p.index[i]*9,k=i*9;for(let c=0;c<9;c++)b[k+c]=o[j+c];}
 return {vertices:o,index:p.index,buffer:expand?b:null,count:p.index.length,transforms:t};
}
function mesh(p,w){if(w.p!==p)throw Error('Workspace mismatch');return {...p.r.m,v:Array.from({length:p.body},(_,i)=>Array.from(w.position.subarray(i*3,i*3+3)))};}
function select(pixelHeight,previous='high'){if(!Number.isFinite(pixelHeight)||pixelHeight<0||!['high','low'].includes(previous))throw Error('Invalid LOD selector');return previous==='high'?(pixelHeight<48?'low':'high'):(pixelHeight>64?'high':'low');}
function bytes(p,w){return {indexed:w.vertices.byteLength+p.index.byteLength,expanded:w.buffer.byteLength,workspace:w.position.byteLength+w.normal.byteLength+w.mat.byteLength+w.vertices.byteLength+w.buffer.byteLength,prepared:p.positions.byteLength+p.index.byteLength+p.bone.byteLength+p.weight.byteLength+p.color.byteLength};}
let api={prepare,workspace,frame,mesh,select,bytes};if(typeof module==='object')module.exports=api;else root.RC39Indexed=api;})(typeof globalThis==='object'?globalThis:this);
