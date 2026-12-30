"""Compare les memes vues avant et apres la reduction de lumiere. python ecart.py <images avant> <images apres> [dossier de donnees]
Noms des images : <lot>_6m.png, <lot>_6m_2.png, <lot>_rue.png... Les vues a 6 m vont dans sauts/reduction.json, lu par controle.py ; on garde la pire. Plus de 8 : le canal le plus change du point depasse 8 sur 255."""
import sys, os, json, re, numpy as np; from PIL import Image; from scipy.ndimage import uniform_filter
A, B = sys.argv[1:3]; R = {}
for f in sorted(os.listdir(B)):
    if not f.endswith('.png') or not os.path.exists(f'{A}/{f}'): continue
    a, b = [np.asarray(Image.open(f'{d}/{f}').convert('RGB'), float) for d in (A, B)]; d = abs(a - b); e = d.max(2); t = abs(uniform_filter((a - b).mean(2), 9)); y, x = np.unravel_index(t.argmax(), t.shape); p8 = round(float((e > 8).mean() * 100), 2)
    print(f'{f[:-4]:16} moyen {d.mean():.2f} ; plus de 8 : {p8} % ; plus de 16 : {(e > 16).mean() * 100:.2f} % ; pire tache de 9 points {t.max():.0f} en {x},{y}'); m = re.match(r'(.+?)_6m', f)
    if m and p8 > R.get(m[1], dict(plus8=-1))['plus8']: R[m[1]] = dict(plus8=p8, vue=f[:-4], moyen=round(float(d.mean()), 2))
if len(sys.argv) > 3: os.makedirs(f'{sys.argv[3]}/sauts', exist_ok=True); F = f'{sys.argv[3]}/sauts/reduction.json'; J = json.load(open(F)) if os.path.exists(F) else {}; J.update(R); json.dump(J, open(F, 'w'), indent=1)
