import subprocess,time
def r(c,sec=300):
    t=time.time()
    try:q=subprocess.run(c,shell=True,capture_output=True,text=True,timeout=sec);print((q.stdout+q.stderr)[-3500:],round(time.time()-t),'s',flush=True)
    except Exception as e:print('ECHEC',str(e)[-300:],flush=True)
r('cd /content && tar xzf p.tgz && nproc && nvidia-smi --query-gpu=name --format=csv,noheader')
r('mkdir -p /content/n && cd /content/n && npm init -y >/dev/null && npm i playwright 2>&1|tail -1 && npx playwright install --with-deps chromium 2>&1|tail -1')
r('mkdir -p /usr/share/glvnd/egl_vendor.d; echo \'{"file_format_version":"1.0.0","ICD":{"library_path":"/usr/lib64-nvidia/libEGL_nvidia.so.0"}}\' > /usr/share/glvnd/egl_vendor.d/10_nvidia.json')
open('/content/n/jeu.cjs','w').write(r'''
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),PRE='/Gametest/jeux/tanks-essai-conduite/',ty={'.js':'text/javascript','.mjs':'text/javascript','.html':'text/html; charset=utf-8','.json':'application/json','.wasm':'application/wasm','.webp':'image/webp'};
const s=http.createServer((q,r)=>{let u=q.url.split('?')[0];if(u.endsWith('/'))u+='index.html';if(!u.startsWith(PRE))return r.writeHead(404).end();fs.readFile('/content/page/'+u.slice(PRE.length),(e,d)=>e?r.writeHead(404).end():r.writeHead(200,{'content-type':ty[path.extname(u)]||'application/octet-stream'}).end(d))}).listen(0,async()=>{
for(const [nom,o] of [['ordinateur',{viewport:{width:1920,height:1080}}],['telephone',{viewport:{width:844,height:390},deviceScaleFactor:3,hasTouch:true,isMobile:true}]]){try{const n=await chromium.launch({channel:'chromium',args:['--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist','--enable-gpu','--no-sandbox']}),c=await n.newContext(o),p=await c.newPage(),err=[];
p.on('console',m=>m.type()=='error'&&err.push(m.text().slice(0,200)));p.on('pageerror',e=>err.push(e.message.slice(0,200)));p.on('response',r=>r.status()>=400&&err.push(r.url()));let t=Date.now();
await p.goto('http://localhost:'+s.address().port+PRE);await p.waitForFunction('window.pret',null,{timeout:90000,polling:200});const ch=Date.now()-t;await p.screenshot({path:nom+'_accueil.jpg'});await p.click('#jouer');
await p.evaluate(()=>{window.I=[];let a=performance.now();const f=t=>{I.push(t-a);a=t;requestAnimationFrame(f)};requestAnimationFrame(f)});await p.keyboard.down('ArrowUp');const im=[];
for(let i=0;i<10;i++){await p.waitForTimeout(1500);im.push(await p.textContent('#vit')+' km/h '+await p.textContent('#ips')+' i/s');if(i==1||i==4)await p.screenshot({path:nom+i+'.jpg'});}
console.log(nom,'chargement',ch,'ms erreurs',err.length,JSON.stringify(err),await p.evaluate(()=>{const g=essai.R.getContext(),e=g.getExtension('WEBGL_debug_renderer_info');const T=I.slice(30).sort((a,b)=>a-b);return JSON.stringify({carte:g.getParameter(e.UNMASKED_RENDERER_WEBGL),n:T.length,med:T[T.length>>1],p95:T[T.length*.95|0],max:T.at(-1),b:essai.bilan()})}),im.join(' | '));await n.close();}catch(e){console.log(nom,'ECHEC',e.message.slice(0,400))}}process.exit()})
''')
r('cd /content/n && LD_LIBRARY_PATH=/usr/lib64-nvidia timeout 240 node jeu.cjs; tar czf im.tgz *.jpg')
