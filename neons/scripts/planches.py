# planches de l'essai a l'aveugle : enseignes masquees, ordre melange ; la cle est dans cle_planches.json, a ne pas donner au juge
import sys, json, math, numpy as np, re; from PIL import Image, ImageFilter, ImageDraw; N=sys.path[0]; sys.argv=['x',N+'/face']
CODE=['BK','CM','DR','FT','GL','HN','JP','KS','LW','PQ']; p=json.load(open(N+'/maquette/plan.json')); B={b['id']:b for b in p['immeubles']}; L=[f'N{i}' for i in range(2,12)]
TXT={'N2':(484,1247,714,1278),'N3':(484,1242,722,1290),'N4':(496,1190,702,1228),'N5':(556,1220,724,1256),'N6':(478,1247,724,1290),'N7':(484,1226,718,1280),'N8':(566,1208,738,1258),'N9':(488,1246,710,1280),'N10':(476,1248,724,1292),'N11':(496,1200,704,1238)}; G={}; V={}
for n in L:
    im=Image.open(f'{N}/face/{n}.png').convert('RGB'); r=TXT[n]; im.paste(im.crop(r).resize((1,1),Image.BOX).resize((r[2]-r[0],r[3]-r[1])),r[:2])
    w=int(B[n]['largeur']/2/24/math.tan(math.radians(34))*750*1.04); im=im.crop((600-w,20,600+w,1440)); V[n]=im; a=np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(6)).resize((96,120),Image.BOX),float); G[n]=(a,np.hypot(np.gradient(a,axis=1),np.gradient(a,axis=0)))
src=open('/tmp/claude-0/s/368334289549/scratchpad/ruines/gris2.py').read(); exec(src[src.index('def corr'):src.index("print('     '")])
M={f'{a}-{b}':round(100*ress(G[a],G[b])) for i,a in enumerate(L) for b in L[i+1:]}; print(sorted(M.items(),key=lambda q:-q[1])[:8])
o=[int(k) for k in np.random.default_rng(1153).permutation(10)]
for nom in ('couleur','gris'):
    P=Image.new('RGB',(5*420,2*1100),'white'); d=ImageDraw.Draw(P)
    for i,k in enumerate(o): v=V[L[k]].copy(); v.thumbnail((400,1050)); P.paste((v.convert('L') if nom=='gris' else v).convert('RGB'),((i%5)*420+10,(i//5)*1100+34)); d.text(((i%5)*420+10,(i//5)*1100+4),CODE[i],fill='black',font_size=24)
    P.save(f'{N}/aveugle_{nom}.png')
json.dump({CODE[i]:L[k] for i,k in enumerate(o)},open(N+'/cle_planches.json','w'))
