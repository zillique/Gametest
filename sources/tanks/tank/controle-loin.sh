# Compare la version de pres et celle de loin a la distance du passage : part des points de l'image dont une couleur change de plus de 24 sur 255. bash controle-loin.sh <dossier> [distance]
cd "$(dirname "$0")"; T=$1; D=${2:-58}
for p in kaki ennemi; do for v in pres loin; do for a in 0 1.45 -1.69 3.14; do SUFFIXE=$a PEINTURE=$p AVANT="T.scene.rotation.y = $a; T.choisis('$v')" node images.cjs $T $T/essai/lod-$p-$v 1920x1080 ocre:soleil "a@[[$D*.97,$D*.19,$D*.155],[0,0,1.1],40]" | tail -1 | grep -v "erreurs 0"; done; done; done
$T/venv/bin/python - $T <<'P'
import sys, numpy as np, scipy.ndimage as nd; from PIL import Image; T = sys.argv[1]; I = lambda p, v, n: np.asarray(Image.open(f'{T}/essai/lod-{p}-{v}/a{n}.png').convert('RGB')).astype(int)
for p in ('kaki', 'ennemi'):
    for n, t in (('0', 'face'), ('1.45', 'profil gauche'), ('-1.69', 'profil droit'), ('3.14', 'arriere')):
        d = abs(I(p, 'pres', n) - I(p, 'loin', n)).max(-1); m = nd.binary_closing(abs(I('kaki', 'pres', n) - I('ennemi', 'pres', n)).max(-1) > 8, iterations=4); print(p, t, 'image entiere : %.3f %%' % (100 * (d > 24).mean()), '| points du tank :', m.sum(), 'changes : %.2f %%' % (100 * (d[m] > 24).mean()))
P
