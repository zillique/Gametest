# python3 compare-dessins.py <avant> <apres> [planche.jpg] : points qui changent, image par image
import sys, os; import numpy as np; from PIL import Image
A, B = sys.argv[1:3]; pl = []; tot = [0, 0]
for n in sorted(os.listdir(A)):
    a, b = [Image.open(f'{d}/{n}').convert('RGB') for d in (A, B)]; d = abs(np.asarray(a).astype(int) - np.asarray(b).astype(int)).max(2); print(f'{n[:-4]:22s} plus de 3 : {(d>3).sum():6d}  plus de 24 : {(d>24).sum():6d} ({(d>24).mean()*100:.3f} %)  ecart le plus fort {d.max()}'); tot[0] = max(tot[0], (d > 24).mean() * 100); tot[1] = max(tot[1], d.max()); pl.append((n, a, b, d))
print('pire image : %.3f %% de points a plus de 24 ; ecart le plus fort %d' % tuple(tot))
if len(sys.argv) > 3:
    k = sorted(pl, key=lambda q: -(q[3] > 24).sum())[:6]; im = Image.new('RGB', (1440, 270 * len(k)))
    for i, (n, a, b, d) in enumerate(k):
        for j, x in enumerate((a, b, Image.fromarray(np.clip(d * 5, 0, 255).astype('uint8')).convert('RGB'))): im.paste(x.resize((480, 270)), (480 * j, 270 * i))
    im.save(sys.argv[3], quality=90)
sys.exit(int(tot[0] >= .1))   # seuil de FICHE-COMBAT.md : moins de 0,1 % de l'image changee
