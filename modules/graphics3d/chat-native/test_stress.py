from pathlib import Path
from playwright.sync_api import sync_playwright
import json,base64,gzip,struct,hashlib,math
P=Path(__file__).parent
models=json.loads((P/'models-opt.json').read_text());checks=[]
for name,m in models.items():
 b=gzip.decompress(base64.b64decode(m['base64']));nv,np,nf=struct.unpack_from('<HHH',b);o=6
 V=[struct.unpack_from('<hhh',b,o+6*i) for i in range(nv)];o+=6*nv
 palette=[struct.unpack_from('<H',b,o+2*i)[0] for i in range(np)];o+=2*np
 faces=[struct.unpack_from('<HHHB',b,o+7*i) for i in range(nf)]
 raw=gzip.decompress(base64.b64decode(m['opt']));o=0
 def u():
  global o
  n=0;k=0
  while True:
   v=raw[o];o+=1;n|=(v&127)<<k;k+=7
   if not v&128:return n
 def d():
  n=u();return -(n+1)//2 if n&1 else n//2
 assert (u(),u(),u())==(nv,np,nf)
 vv=[[0,0,0] for _ in range(nv)]
 for k in range(3):
  a=0
  for q in vv:a+=d();q[k]=a
 pp=[u() for _ in range(np)];ff=[];a=0
 for i in range(nf):a+=d();bb=a+d();cc=bb+d();ff.append([a,bb,cc,0])
 for q in ff:q[3]=u()
 assert o==len(raw)
 from collections import Counter
 assert Counter(tuple([V[a],V[b],V[c],palette[k]]) for a,b,c,k in faces)==Counter(tuple([tuple(vv[a]),tuple(vv[b]),tuple(vv[c]),pp[k]]) for a,b,c,k in ff),name
 checks.append({'asset':name,'vertices':nv,'triangles':nf,'lossless_after_quantization':True})
print('asset roundtrip',len(checks))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':390,'height':900});err=[];page.on('pageerror',lambda e:err.append(str(e)))
 page.set_content('<meta name="viewport" content="width=device-width,initial-scale=1">'+(P/'appblock.html').read_text());page.wait_for_function("document.getElementById('hint').textContent.startsWith('Clicca')");page.click('#top');page.wait_for_timeout(100)
 box=page.locator('#map').bounding_box();scale=450/7.6;a=math.radians(38);clicked=[]
 for target,x,y in [('Riven',1,3),('Goblin',3,1)]:
  u=340+(math.cos(a)*(x-2)-math.sin(a)*(y-2))*scale;v=450*.53+(math.sin(a)*(x-2)+math.cos(a)*(y-2))*scale
  for dx,dy in [(0,0),(2,0),(-2,0),(0,2),(0,-2),(4,0),(-4,0)]:
   page.mouse.click(box['x']+(u+dx)/680*box['width'],box['y']+(v+dy)/450*box['height']);page.wait_for_timeout(50)
   popup=page.locator('#popup');
   if popup.is_visible() and popup.locator('strong').inner_text()==target:
    r=popup.bounding_box();assert r['x']>=box['x'] and r['y']>=box['y'] and r['x']+r['width']<=box['x']+box['width']+.5 and r['y']+r['height']<=box['y']+box['height']+.5
    clicked.append(target);popup.get_by_role('button',name='Chiudi dettagli').click();break
  else:raise AssertionError(target)
 stress=page.evaluate('''async()=>{let angle=document.getElementById('angle'),tilt=document.getElementById('tilt'),c=document.getElementById('map'),ctx=c.getContext('2d');let count=0,min=Infinity,max=0;for(let e of [12,35,60,90])for(let a=0;a<360;a+=15){tilt.value=e;tilt.dispatchEvent(new Event('input'));angle.value=a;angle.dispatchEvent(new Event('input'));await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));let data=ctx.getImageData(0,0,c.width,c.height).data,n=0;for(let i=0;i<data.length;i+=4)if(data[i]>45||data[i+1]>45||data[i+2]>45)n++;if(n<1000)throw Error('Empty frame');min=Math.min(n,min);max=Math.max(n,max);count++}return {count,min,max}}''')
 assert not err;print('pixel picking',clicked,'camera',stress);b.close()
(P/'stress-results.json').write_text(json.dumps({'assets':checks,'object_pixel_picking':clicked,'camera':stress,'errors':err},indent=2))
