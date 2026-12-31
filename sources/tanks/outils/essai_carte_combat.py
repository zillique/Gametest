"""Essai de la page de combat sur une vraie carte graphique (Colab) : temps de chargement avant/apres, et fluidite pendant une partie jouee en temps reel par le pilote.
Mettre dans /content : p2.tgz, archive de deux dossiers « avant » et « apres » faits par outils/publie_conduite.cjs <tanks> <dossier> combat. Toujours lancer en tache de fond."""
import subprocess,time
def r(c,sec=300):
    t=time.time()
    try:q=subprocess.run(c,shell=True,capture_output=True,text=True,timeout=sec);print((q.stdout+q.stderr)[-3500:],round(time.time()-t),'s',flush=True)
    except Exception as e:print('ECHEC',str(e)[-300:],flush=True)
r('cd /content && tar xzf p2.tgz && nproc && nvidia-smi --query-gpu=name --format=csv,noheader')
r('mkdir -p /content/n && cd /content/n && npm init -y >/dev/null && npm i playwright 2>&1|tail -1 && npx playwright install --with-deps chromium 2>&1|tail -1')
r('mkdir -p /usr/share/glvnd/egl_vendor.d; echo \'{"file_format_version":"1.0.0","ICD":{"library_path":"/usr/lib64-nvidia/libEGL_nvidia.so.0"}}\' > /usr/share/glvnd/egl_vendor.d/10_nvidia.json')
open('/content/n/combat.cjs','w').write(r'''
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),PRE='/Gametest/jeux/tanks-combat-premier-jet/',ty={'.js':'text/javascript','.mjs':'text/javascript','.webp':'image/webp','.html':'text/html; charset=utf-8','.json':'application/json','.wasm':'application/wasm','.mp3':'audio/mpeg'};let DOS='apres';
const s=http.createServer((q,r)=>{let u=q.url.split('?')[0];if(u.endsWith('/'))u+='index.html';fs.readFile('/content/'+DOS+'/'+u.slice(PRE.length),(e,d)=>e?r.writeHead(404).end():r.writeHead(200,{'content-type':ty[path.extname(u)]||'application/octet-stream'}).end(d))}).listen(0,async()=>{
const ouvre=async(d,o,q)=>{DOS=d;const n=await chromium.launch({channel:'chromium',args:['--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist','--enable-gpu','--no-sandbox','--disable-gpu-shader-disk-cache']}),c=await n.newContext(o),p=await c.newPage(),err=[];p.on('pageerror',e=>err.push(e.message.slice(0,200)));p.on('console',m=>m.type()=='error'&&err.push(m.text().slice(0,200)));const t=Date.now();await p.goto('http://localhost:'+s.address().port+PRE+q);await p.waitForFunction('window.pret',null,{timeout:200000,polling:100});
// deux lectures de l'image : le travail repousse par la page est compris dans le temps
await p.evaluate(()=>{const g=essai.R.getContext(),b=new Uint8Array(4);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,b)});await p.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok))));return {n,p,err,ms:Date.now()-t}};
const O={ordinateur:{viewport:{width:1920,height:1080}},telephone:{viewport:{width:844,height:390},deviceScaleFactor:3,hasTouch:true,isMobile:true}};
for(let i=0;i<3;i++)for(const nom in O)for(const d of ['avant','apres']){const x=await ouvre(d,O[nom],'?net');console.log('CHARGE',nom,d,x.ms,'erreurs',x.err.length,x.err.join(' | '));await x.n.close()}
for(const nom in O){const x=await ouvre('apres',O[nom],'?net&mesure');console.log('ETAPES',nom,await x.p.evaluate(()=>JSON.stringify(essai.prets)));await x.n.close()}
for(const nom in O)for(const g of [3,8]){const x=await ouvre('apres',O[nom],'?net&niveau=normal&graine='+g),p=x.p;await p.evaluate(g=>{essai.demarre();const pil=essai.pilote(g);window.M={I:[],G:[],a:0,t:0};essai.com.lis=()=>{const k=pil.commande(),q=essai.P.etat,b=Math.atan2(k.point[0]-q.x,k.point[2]-q.z);essai.C.lacet=b;return k};let a=performance.now(),n=0;const f=t=>{if(n++>10){const i=essai.R.info.render;M.I.push(t-a);M.G.push([i.calls,i.triangles,essai.p.epaves?.length||0]);if(i.calls>M.a||i.triangles>M.t){M.a=Math.max(M.a,i.calls);M.t=Math.max(M.t,i.triangles)}}a=t;if(!essai.p.fin)requestAnimationFrame(f)};requestAnimationFrame(f)},g);
for(let i=0;i<8;i++){await p.waitForTimeout(12000);await p.screenshot({path:nom+'_'+g+'_'+i+'.jpg'});if(await p.evaluate(()=>!!essai.p.fin))break}
console.log('JEU',nom,g,'erreurs',x.err.length,x.err.join(' | '),await p.evaluate(()=>{const T=[...M.I].sort((a,b)=>a-b),q=(i,f)=>{const L=M.G.map(v=>v[i]).sort((a,b)=>a-b);return L[L.length*f|0]};return JSON.stringify({carte:essai.R.getContext().getParameter(essai.R.getContext().getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),images:T.length,par_seconde:Math.round(1000*T.length/T.reduce((a,b)=>a+b,0)),sous_33ms:+(T.filter(v=>v<33.4).length/T.length*100).toFixed(1),pire_ms:T.at(-1),appels:[q(0,.5),q(0,.95),M.a],triangles:[q(1,.5),q(1,.95),M.t],fin:!!essai.p.fin,temps:Math.round(essai.p.temps),detruits:essai.p.detruits})}));await x.n.close()}
process.exit()})
''')
if __name__=='__main__': subprocess.Popen("cd /content/n && export LD_LIBRARY_PATH=/usr/lib64-nvidia; timeout 1500 node combat.cjs > combat.log 2>&1; tar czf im.tgz *.jpg; echo FIN >> combat.log",shell=True,start_new_session=True); print('lance')
