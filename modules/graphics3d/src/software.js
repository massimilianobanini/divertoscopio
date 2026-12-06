/* CPU depth-buffered 3D fallback. No external dependencies. Same geometry and camera as WebGL. */
(function(root){'use strict';
const base=typeof module==='object'?require('./renderer.js'): {Renderer:root.GraphicsRenderer,dir:root.GraphicsMeshes.dir};
const {Renderer,dir}=base;
// RC22: bounded deterministic patterns; local cell coordinates only.
function particleSample(effect, seed, k, time){
 const h0=((Math.imul(seed+k+1,2654435761)>>>0)%997)/997;
 const fract=x=>((x%1)+1)%1, a=k*2.399963+seed%31, t=fract(time*.32+h0), r=.08+.27*((k%5)/4);
 let x=Math.cos(a)*r,y=Math.sin(a)*r,z=.1+.8*t,size=1,alpha=.35+.45*Math.sin(Math.PI*t),shape='dot';
 switch(effect){
 case 'fire': {let rr=r*(1-.65*t),angle=a+time*.9;x=Math.cos(angle)*rr;y=Math.sin(angle)*rr;shape='spark';break;}
 case 'frost': x=Math.cos(a+time*.22)*r;y=Math.sin(a+time*.22)*r;z=.9-.8*t;shape='cross';break;
 case 'poison': x=Math.cos(a+time*.35)*r;y=Math.sin(a+time*.35)*r;z=.10+.24*t;size=2;alpha*=.8;shape='dot';break;
 case 'lightning': x=.26*Math.sin(k*2.7+Math.floor(time*5));y=.18*Math.cos(k*1.7+Math.floor(time*5));z=.1+.8*(k/11);shape='spark';alpha=.8;break;
 case 'arcane': x=Math.cos(a+time*1.4)*r;y=Math.sin(a+time*1.4)*r;z=.5+.3*Math.sin(a+time);shape='cross';break;
 case 'radiant': {let rr=.04+.37*t;x=Math.cos(a)*rr;y=Math.sin(a)*rr;z=.5+.36*Math.sin(a)*t;shape='cross';break;}
 case 'shadow': {let rr=.40-.34*t;x=Math.cos(a-time*.45)*rr;y=Math.sin(a-time*.45)*rr;z=.9-.8*t;alpha*=.75;break;}
 case 'mist': x=.38*Math.sin(a+time*.22);y=.38*Math.cos(a-time*.18);z=.23+.17*Math.sin(a+time*.35);size=2;alpha*=.60;break;
 default: throw Error('Effetto sconosciuto');
 }
 return {x,y,z,size,alpha,shape};
}
// RC32: bilinear coverage of four depth comparisons, not interpolated depths.
// Samples outside the authorized shadow map never occlude; no new light sources.
function softCoverage(shadow,x,y,z){
 const px=x-.5,py=y-.5,ix=Math.floor(px),iy=Math.floor(py),a=px-ix,b=py-iy,N=shadow.N,d=shadow.depth,threshold=z-shadow.bias;
 let v=0;
 // RC33: common interior path, preserve RC32 accumulation order and bias.
 if(ix>=0&&ix+1<N&&iy>=0&&iy+1<N){const i=iy*N+ix,top=1-b,left=1-a;
  if(threshold>d[i])v+=left*top;if(threshold>d[i+1])v+=a*top;
  if(threshold>d[i+N])v+=left*b;if(threshold>d[i+N+1])v+=a*b;return v;
 }
 if(iy>=0&&iy<N){if(ix>=0&&ix<N&&threshold>d[iy*N+ix])v+=(1-a)*(1-b);if(ix+1>=0&&ix+1<N&&threshold>d[iy*N+ix+1])v+=a*(1-b);}
 if(iy+1>=0&&iy+1<N){if(ix>=0&&ix<N&&threshold>d[(iy+1)*N+ix])v+=(1-a)*b;if(ix+1>=0&&ix+1<N&&threshold>d[(iy+1)*N+ix+1])v+=a*b;}
 return v;
}
class SoftwareRenderer extends Renderer {
 constructor(canvas){super(canvas,true);this.ctx=canvas.getContext('2d',{alpha:false});if(!this.ctx)throw Error('Canvas 2D non disponibile');this.backend='software';this.hitIds=[];this.ids=null;}
 createMesh(data){return {buffer:new Float32Array(data)};}
 freeMesh(){}
 resize(){const c=this.canvas,w=Math.max(1,c.clientWidth),h=Math.max(1,c.clientHeight),scale=Math.min(1,640/Math.max(w,h));c.width=Math.max(1,Math.round(w*scale));c.height=Math.max(1,Math.round(h*scale));this.draw();}
 // Artistic directional shadows; geometry only from the current authorised projection.
 // Camera cuts affect casters. Memory and annotation meshes do not cast shadows.
 visibleGroups(){const {f}=this.axes();return this.groups.filter(g=>{if((g.phase>this.visible&&(!this.phaseIds||this.phaseIds.has(g.id)))||!g.obj.count)return false;if(g.dir){let d=dir[g.dir.d],low=this.opts.cut&&(this.cam.elev>=80||d[0]*f[0]+d[1]*f[1]>-.03);return g.dir.low===low;}return true;});}
 shadowMap(groups){
  if(!this.opts.lighting||this.opts.shadows===false||this.opts.quality!=='detail'){this.shadowCache=null;return null;}
  // Orthographic light-space, deterministic and independent of the player's zoom.
  const L=[-.35,-.65,1.2],len=Math.hypot(...L),l=L.map(v=>v/len),n=Math.hypot(l[0],l[1]),r=[-l[1]/n,l[0]/n,0],u=[l[1]*r[2]-l[2]*r[1],l[2]*r[0]-l[0]*r[2],l[0]*r[1]-l[1]*r[0]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  let mem=new Set(this.view.entities.filter(e=>e.memory||e.type==='volume'||e.type==='marker').map(e=>e.id)),cells=new Set(this.view.cells.filter(c=>c.memory||c.surface===false).map(c=>c.at.join(','))),edges=new Set(this.view.edges.filter(e=>e.memory).map(e=>e.id));
  let casters=groups.filter(g=>!g.id.startsWith('fp:')).filter(g=>g.id.startsWith('e:')||g.id.startsWith('el:')?!mem.has(g.hit.id):g.id.startsWith('c:')?!cells.has(g.id.slice(2)):!edges.has(g.id.slice(g.id.indexOf(':')+1)));
  if(!casters.length||casters.reduce((n,g)=>n+g.obj.count,0)>550000){this.shadowCache=null;return null;}
  let sig=casters.map(g=>[g.obj,this.offsetFor(g).join(',')]);if(this.shadowCache&&sig.length===this.shadowCache.sig.length&&sig.every((v,i)=>v[0]===this.shadowCache.sig[i][0]&&v[1]===this.shadowCache.sig[i][1]))return this.shadowCache;
  let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity;
  for(let g of casters){let b=g.obj.buffer,o=this.offsetFor(g);for(let i=0;i<b.length;i+=9){let p=[b[i]+o[0],b[i+1]+o[1],b[i+2]+o[2]],x=dot(p,r),y=dot(p,u);x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y);}}
  const N=256,span=Math.max(x1-x0,y1-y0,.1)+.08,k=(N-1)/span,cx=(x0+x1)/2,cy=(y0+y1)/2;
  const project=p=>[(dot(p,r)-cx)*k+(N-1)/2,(dot(p,u)-cy)*k+(N-1)/2,-dot(p,l)],depth=new Float32Array(N*N);depth.fill(Infinity);
  for(let g of casters){let b=g.obj.buffer,o=this.offsetFor(g);for(let j=0;j<b.length;j+=27){let p=[];for(let i=0;i<3;i++){let q=j+i*9;p.push(project([b[q]+o[0],b[q+1]+o[1],b[q+2]+o[2]]));}let [[a,A,za],[b0,B,zb],[d,D,zd]]=p,den=(B-D)*(a-d)+(d-b0)*(A-D);if(Math.abs(den)<1e-8)continue;let minx=Math.max(0,Math.floor(Math.min(a,b0,d))),maxx=Math.min(N-1,Math.ceil(Math.max(a,b0,d))),miny=Math.max(0,Math.floor(Math.min(A,B,D))),maxy=Math.min(N-1,Math.ceil(Math.max(A,B,D)));for(let y=miny;y<=maxy;y++)for(let x=minx;x<=maxx;x++){let q=((B-D)*(x+.5-d)+(d-b0)*(y+.5-D))/den,t=((D-A)*(x+.5-d)+(a-d)*(y+.5-D))/den,v=1-q-t;if(q< -1e-7||t< -1e-7||v< -1e-7)continue;let z=q*za+t*zb+v*zd,i=y*N+x;if(z<depth[i])depth[i]=z;}}}
  this.shadowCache={sig,project,depth,N,bias:Math.max(.018,1.5/k)};return this.shadowCache;
 }
 draw(){const c=this.canvas,w=c.width,h=c.height;if(!this.ctx||!w||!h)return;
  const {r,u,f}=this.axes(),span=this.cam.radius/this.cam.zoom,sx=w/(2*span*Math.max(1,w/h)),sy=h/(2*span*Math.max(1,h/w)),center=this.cam.center;
  const img=this.ctx.createImageData(w,h),pixels=img.data,zbuf=new Float32Array(w*h),ids=new Uint32Array(w*h);zbuf.fill(Infinity);for(let i=0;i<pixels.length;i+=4){pixels[i]=14;pixels[i+1]=22;pixels[i+2]=27;pixels[i+3]=255;}
  const groups=this.visibleGroups(),shadow=this.shadowMap(groups),hits=[null],light=[-.35,-.65,1.2],ll=Math.hypot(...light),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];let shadowPixels=new Uint8Array(w*h),softPixels=new Uint8Array(w*h),annotations=new Set(this.view.entities.filter(e=>['volume','marker'].includes(e.type)).map(e=>e.id));
  const artistic=!!shadow&&this.opts.style!=='voxel',memory=new Set(this.view.entities.filter(e=>e.memory).map(e=>'e:'+e.id)),memoryCells=new Set(this.view.cells.filter(c=>c.memory||c.surface===false).map(c=>'c:'+c.at.join(','))),memoryEdges=new Set(this.view.edges.filter(e=>e.memory).flatMap(e=>['w:'+e.id,'wl:'+e.id]));
  for(const g of groups){const hit=g.hit?hits.push(g.hit)-1:0,buf=g.obj.buffer,offset=this.offsetFor(g),tint=this.effectTint(g),annotation=g.id.startsWith('fp:')||(g.hit?.kind==='entity'&&annotations.has(g.hit.id)),art=artistic&&!annotation&&!memory.has(g.id)&&!memory.has('e:'+g.hit?.id)&&!memoryCells.has(g.id)&&!memoryEdges.has(g.id);
   for(let j=0;j<buf.length;j+=27){let X=[],Y=[],Z=[],Q=[];for(let k=0;k<3;k++){let i=j+9*k,p=[buf[i]+offset[0],buf[i+1]+offset[1],buf[i+2]+offset[2]],v=p.map((t,i)=>t-center[i]);X.push(w/2+dot(v,r)*sx);Y.push(h/2-dot(v,u)*sy);Z.push(-dot(v,f));if(shadow&&!annotation)Q.push(shadow.project(p));}
    let [a,b,d]=X,[A,B,D]=Y,den=(B-D)*(a-d)+(d-b)*(A-D);if(Math.abs(den)<1e-8)continue;
    let x0=Math.max(0,Math.floor(Math.min(...X))),x1=Math.min(w-1,Math.ceil(Math.max(...X))),y0=Math.max(0,Math.floor(Math.min(...Y))),y1=Math.min(h-1,Math.ceil(Math.max(...Y)));if(x1<x0||y1<y0)continue;
    let diffuse=Math.max(0,dot([buf[j+3],buf[j+4],buf[j+5]],light)/ll),shade=(this.opts.lighting?.5+.5*diffuse:1)*tint,R=Math.round(buf[j+6]*shade*255),G=Math.round(buf[j+7]*shade*255),B2=Math.round(buf[j+8]*shade*255);
    // RC30: match the GPU's interpolated vertex lighting on curved surfaces.
    // Preserve the original fast path for flat normals, unlit rendering and every old mesh.
    const smooth=this.opts.lighting&&(buf[j+3]!==buf[j+12]||buf[j+4]!==buf[j+13]||buf[j+5]!==buf[j+14]||buf[j+3]!==buf[j+21]||buf[j+4]!==buf[j+22]||buf[j+5]!==buf[j+23]);let d1=diffuse,d2=diffuse;if(smooth){d1=Math.max(0,dot([buf[j+12],buf[j+13],buf[j+14]],light)/ll);d2=Math.max(0,dot([buf[j+21],buf[j+22],buf[j+23]],light)/ll);}
    const flatArt=art&&!smooth,flatSh=flatArt?(.5+.5*diffuse)*tint*255:0,flatR=buf[j+6]*flatSh*(.91+.19*diffuse),flatG=buf[j+7]*flatSh*(.99+.025*diffuse),flatB=buf[j+8]*flatSh*(1.12-.18*diffuse);
    for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){let q=((B-D)*(x+.5-d)+(d-b)*(y+.5-D))/den,t=((D-A)*(x+.5-d)+(a-d)*(y+.5-D))/den,v=1-q-t;if(q< -1e-7||t< -1e-7||v< -1e-7)continue;let z=q*Z[0]+t*Z[1]+v*Z[2],i=y*w+x;if(z>=zbuf[i]-1e-7)continue;zbuf[i]=z;ids[i]=hit;let m=i*4,shade2=1,df=smooth?q*diffuse+t*d1+v*d2:diffuse;shadowPixels[i]=0;softPixels[i]=0;
      if(art){let occ=0;if(Q.length&&df>.1){occ=softCoverage(shadow,q*Q[0][0]+t*Q[1][0]+v*Q[2][0],q*Q[0][1]+t*Q[1][1]+v*Q[2][1],q*Q[0][2]+t*Q[1][2]+v*Q[2][2]);if(occ>0)shadowPixels[i]=1;if(occ>1e-6&&occ<1-1e-6)softPixels[i]=1;}
       // Warm lit faces, cool ambient fill; only cosmetic RGB, not visibility.
       if(flatArt){pixels[m]=Math.round(flatR*(1-.39*occ));pixels[m+1]=Math.round(flatG*(1-.33*occ));pixels[m+2]=Math.round(flatB*(1-.24*occ));}else{let sh=(.5+.5*df)*tint*255;pixels[m]=Math.round(buf[j+6]*sh*(.91+.19*df)*(1-.39*occ));pixels[m+1]=Math.round(buf[j+7]*sh*(.99+.025*df)*(1-.33*occ));pixels[m+2]=Math.round(buf[j+8]*sh*(1.12-.18*df)*(1-.24*occ));}
      }else{if(Q.length&&df>.1){let lx=Math.floor(q*Q[0][0]+t*Q[1][0]+v*Q[2][0]),ly=Math.floor(q*Q[0][1]+t*Q[1][1]+v*Q[2][1]),lz=q*Q[0][2]+t*Q[1][2]+v*Q[2][2];if(lx>=0&&lx<shadow.N&&ly>=0&&ly<shadow.N&&lz>shadow.depth[ly*shadow.N+lx]+shadow.bias){shade2=.67;shadowPixels[i]=1;}}if(smooth){let sh=(.5+.5*df)*tint*shade2*255;pixels[m]=Math.round(buf[j+6]*sh);pixels[m+1]=Math.round(buf[j+7]*sh);pixels[m+2]=Math.round(buf[j+8]*sh);}else{pixels[m]=Math.round(R*shade2);pixels[m+1]=Math.round(G*shade2);pixels[m+2]=Math.round(B2*shade2);}}}

   }
  }
  this.particleCount=0;this.particlePixels=0;
  if(Number.isFinite(this.particlePhase)){
   const palette={fire:[255,156,62],frost:[156,224,255],poison:[139,226,88],lightning:[255,239,135],arcane:[207,165,255],radiant:[255,239,183],shadow:[153,119,205],mist:[181,208,220]};
   const visible=new Set(groups.filter(g=>g.effect).map(g=>g.hit.id));let count=0;
   for(const e of this.view.entities){if(count>=384)break;if(!visible.has(e.id)||e.memory||e.type!=='volume'||!palette[e.variant.effect])continue;
    const col=palette[e.variant.effect],height=e.variant.height_m/this.view.scale,z=e.z/this.view.scale,seed=Array.from(e.id).reduce((a,c)=>(Math.imul(a,31)+c.charCodeAt(0))>>>0,2166136261);
    for(let k=0;k<12&&count<384;k++,count++){let sample=particleSample(e.variant.effect,seed,k,this.particlePhase),p=[e.at[0]+sample.x,e.at[1]+sample.y,z+height*sample.z],v=p.map((q,i)=>q-center[i]),x=Math.round(w/2+dot(v,r)*sx),y=Math.round(h/2-dot(v,u)*sy),depth=-dot(v,f),{size,alpha,shape}=sample;
     for(let dy=-size;dy<=size;dy++)for(let dx=-size;dx<=size;dx++){if((shape==='spark'?dx!==0:shape==='cross'?dx!==0&&dy!==0:dx*dx+dy*dy>size*size)||x+dx<0||x+dx>=w||y+dy<0||y+dy>=h)continue;let i=(y+dy)*w+x+dx,hit=hits[ids[i]];if(depth>=zbuf[i]||(hit?.kind==='entity'&&hit.id!==e.id))continue;let j=i*4;for(let q=0;q<3;q++)pixels[j+q]=Math.round(pixels[j+q]*(1-alpha)+col[q]*alpha);this.particlePixels++;}
    }
   }this.particleCount=count;
  }
  this.ctx.putImageData(img,0,0);this.ids=ids;this.hitIds=hits;this.shadowPixels=shadowPixels.reduce((n,x)=>n+x,0);this.softShadowPixels=softPixels.reduce((n,x)=>n+x,0);
 }
 pick(x,y){let c=this.canvas,px=Math.floor(x*c.width/c.clientWidth),py=Math.floor(y*c.height/c.clientHeight);return this.ids&&px>=0&&py>=0&&px<c.width&&py<c.height?this.hitIds[this.ids[py*c.width+px]]??null:null;}
 destroy(){this.cache.clear();this.groups=[];this.ids=null;this.hitIds=[];this.shadowCache=null;}
}
SoftwareRenderer.particleSample=particleSample;SoftwareRenderer.softCoverage=softCoverage;
if(typeof module==='object')module.exports=SoftwareRenderer;else root.GraphicsSoftwareRenderer=SoftwareRenderer;
})(globalThis);
