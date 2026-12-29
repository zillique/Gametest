# Images des etats, du tank ennemi et de la version de loin, puis planche-etats.png. bash etats.sh <dossier de travail>
T=$1; cd "$(dirname "$0")"; # plongees a 35 et 50 degres sur le pied des flammes : aucun bord droit
PF="p35@[[-7.6,4.0,5.8],[-2.0,.2,1.3],36] p50@[[-5.9,3.0,7.3],[-2.0,.2,1.3],36]"; PD="p35@[[4.9,-4.2,5.7],[-.6,-.3,1.2],36] p50@[[3.4,-3.2,6.9],[-.6,-.3,1.2],36]"
V="avant arriere profil dessus=20,0 canon=8,2 roues"; C="1920x1080"; TIRS="$(cat tirs.js)"
i() { node images.cjs $T $T/etats/$1 $C $2 "${@:3}" | tail -1; }
ETAT='{"etat":{"abime":1,"chenille":[1,0]},"temps":8}' AVANT="$TIRS" i abime ocre:soleil avant arriere profil dessus canon roues 'impact@[[4.6,2.9,2.1],[1.9,.9,1.45],30]' 'jupe@[[1.6,5.2,1.6],[0,1.5,1.1],40]'
ETAT='{"etat":{"abime":1,"feu":1},"temps":8}' AVANT="$TIRS" i feu ocre:soleil avant arriere profil dessus canon roues $PF
ETAT='{"etat":{"abime":1,"feu":1},"temps":8}' AVANT="$TIRS" i feu-ombre neons:ombre avant arriere
K='[[-5.6,3.6,2.9],[-1.9,.1,1.85],46]'; ETAT='{"etat":{"abime":1,"feu":1},"temps":8}' AVANT="$TIRS" i feu-suite neons:ombre "s0@$K@8" "s1@$K@8.1" "s2@$K@8.2" "s3@$K@8.3" "s4@$K@8.4" "s5@$K@8.5"   # six images a 0,1 s d'ecart
ETAT='{"etat":{"detruit":1},"temps":8}' i detruit ocre:soleil avant arriere profil canon roues 'droite@[[2.2,-6.2,1.9],[-.3,-1.2,.9],42]' 'trou@[[4.6,1.2,2.4],[2.0,.8,1.1],34]' $PD
ETAT='{"etat":{"detruit":1,"fumee":0.25},"temps":8}' i detruit ocre:soleil dessus
ETAT='{"etat":{"detruit":1},"temps":8}' i detruit-ombre neons:ombre avant arriere
PEINTURE=ennemi i ennemi ocre:soleil avant arriere profil dessus=20,0 canon=8,2 roues 'loin62@[[60,9.5,7.5],[0,0,1.1],40]'
PEINTURE=ennemi i ennemi-ombre neons:ombre avant=20,4 arriere=-28,2
PEINTURE=ennemi ETAT='{"etat":{"detruit":1},"temps":8}' i ennemi-detruit ocre:soleil avant
for v in pres loin; do AVANT="T.choisis('$v')" i version-$v ocre:soleil 'a58@[[56.3,11,9],[0,0,1.1],40]' 'zoom@[[56.3,11,9],[0,0,1.1],7.2]'; done
AVANT="const e = creeTank(T.modele, { peinture: 'ennemi' }); e.scene.position.set(-2.2, 0, 17); e.scene.rotation.y = Math.PI * .93; sc.add(e.scene); e.maj({ azimut: 9, elevation: 0, temps: 3, camera: cam }); sc.updateMatrixWorld(true);" i duel ocre:soleil 'duel@[[-9.5,3.4,3.6],[9,-1.2,1.0],48]'
$T/venv/bin/python - $T <<'P'
import sys; from PIL import Image, ImageDraw, ImageFont
T = sys.argv[1]; P = Image.new('RGB', (1920, 2880)); d = ImageDraw.Draw(P); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
L = [('intact', f'{T}/avant-soleil.png'), ('abîmé, chenille gauche rompue', f'{T}/etats/abime/avant.png'), ('en feu', f'{T}/etats/feu/arriere.png'), ('en feu, à l\'ombre', f'{T}/etats/feu-ombre/arriere.png'), ('détruit', f'{T}/etats/detruit/avant.png'), ('détruit, à l\'ombre', f'{T}/etats/detruit-ombre/arriere.png'), ('ennemi', f'{T}/etats/ennemi/avant.png'), ('à 58 m, agrandi : 60 000 triangles à gauche, 15 000 à droite', None)]
for i, (t, p) in enumerate(L):
    x, y = i % 2 * 960, i // 2 * 540
    if p: P.paste(Image.open(p).convert('RGB').resize((960, 540), Image.LANCZOS), (x, y))
    else:
        for j, v in enumerate(('pres', 'loin')): P.paste(Image.open(f'{T}/etats/version-{v}/zoom.png').convert('RGB').crop((440, 0, 1400, 1080)).resize((480, 540), Image.LANCZOS), (x + j * 480, y))
    d.rectangle([x, y, x + 20 + d.textlength(t, f), y + 36], fill=(0, 0, 0)); d.text((x + 10, y + 5), t, font=f, fill=(255, 255, 255))
for j in range(6):
    x, y, t = j % 3 * 640, 2160 + j // 3 * 360, f'{j / 10:.1f} s'.replace('.', ','); P.paste(Image.open(f'{T}/etats/feu-suite/s{j}.png').convert('RGB').resize((640, 360), Image.LANCZOS), (x, y)); d.rectangle([x, y, x + 20 + d.textlength(t, f), y + 36], fill=(0, 0, 0)); d.text((x + 10, y + 5), t, font=f, fill=(255, 255, 255))
P.save(f'{T}/planche-etats.png'); print('planche-etats.png')
P
echo FINI
