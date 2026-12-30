"""Triangles du niveau de pres qui ne se voient jamais d'une chaussee, a moins de 33 m : inutile de les fabriquer. python faces.py <dossier> V2,V3
Ecrit <dossier>/formes/caches_<id>.json : combien par matiere et par face (nord, est, sud, ouest, dessus), pour savoir quoi enlever"""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from forge import lit_glb; from visible import Visible, PLAN
import limites
S=sys.argv[1]; G=json.load(open(f'{S}/lots.json'))['lots']; com={}
for m,a,*_ in lit_glb(f'{S}/communs.glb'): q,k,gr=m.split('.'); com.setdefault((q,int(k)),[]).append((gr,a['p'][a['i'].reshape(-1,3)].astype(float)))
for n in sys.argv[2].split(','):
    b=next(q for q in PLAN['immeubles'] if q['id']==n); own=[(m,a['p'][a['i'].reshape(-1,3)].astype(float)) for m,a,*_ in lit_glb(f'{S}/{n}_0.glb')]; D=np.fromfile(f'{S}/{n}.bin','<f4').reshape(-1,24); inst=[]
    for m,(a,nb) in G[n]['modeles'].items():
        for d in D[a:a+nb]: inst.append([(g,t@d[:12].reshape(4,3)[:3]+d[9:12]) for g,t in com.get((m,0),[])])
    q=b['orientation']%180!=0; w,d=(b['profondeur'],b['largeur']) if q else (b['largeur'],b['profondeur']); H=limites.hauteur(b)[0]; V=Visible(n); r=.35
    corps=[] if b.get('profil') else [(b['x']-w/2+r,0,b['z']-d/2+r,b['x']+w/2-r,H-.3,b['z']+d/2-r)]
    V.corps(corps); B=limites.bord(n,b['quartier'],b['x']-w/2,b['z']-d/2,b['x']+w/2,b['z']+d/2); e=V.yeux; V.yeux=e[np.array([limites.loin(B,x,z)<=33 for x,_,z in e])]
    def vu(g,t):
        N=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]; c=t.mean(1)+N*.02; o=np.zeros(len(t),bool)
        for i in range(len(t)):
            v=V.libres(c[i]); 
            if len(v): s=v@N[i]; o[i]=(s>-.02).any() or g=='feuilles'
        return o
    tot=k=0; J={}
    for g,t in own:
        o=vu(g,t); tot+=len(t); k+=o.sum(); N=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[~o]
        for v in N: a=int(np.abs(v).argmax()); f='dessus ou dessous' if a==1 else (('ouest','est') if a==0 else ('nord','sud'))[int(v[a]>0)]; J[f'{g} {f}']=J.get(f'{g} {f}',0)+1
    for i in inst: m=sum(len(t) for _,t in i); v=any(vu(g,t).any() for g,t in i); tot+=m; k+=m*v; J['exemplaires entiers']=J.get('exemplaires entiers',0)+m*(not v)
    print(n,'triangles',tot,'visibles un jour, a moins de 33 m',k,'%.0f %%'%(k/tot*100),'yeux',len(V.yeux),flush=True)
    os.makedirs(f'{S}/formes',exist_ok=True); json.dump({'triangles':int(tot),'visibles':int(k),'caches':J},open(f'{S}/formes/caches_{n}.json','w'))
