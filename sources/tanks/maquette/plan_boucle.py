# Trace les deux circuits sur la vue de dessus : python plan_boucle.py <dessus.png> <sortie.png>
import json, sys, math, os, subprocess
from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[1]).convert('RGB'); W, H = im.size; ici = os.path.dirname(os.path.abspath(__file__)); T = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', "import {parcours} from './trajet.js'; import {readFileSync} from 'fs'; const p = JSON.parse(readFileSync('plan.json')); console.log(JSON.stringify(Object.fromEntries(Object.entries(p.trajets).map(([k, v]) => [k, parcours(v)]))))"], cwd=ici)); d = ImageDraw.Draw(im, 'RGBA'); f = H / 2 / math.tan(math.radians(16.4) / 2)
P = lambda x, z: (W / 2 + x * f / 560, H / 2 + z * f / 560); F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s); u = W / 1400
for nom, c, dec in (('ceinture', (40, 150, 255), 1.1), ('circuit', (255, 214, 0), -1.1)):
    q = [(a['x'] + math.cos(a['cap']) * dec, a['z'] - math.sin(a['cap']) * dec, a['cap']) for a in T[nom]['points']]; l = [P(x, z) for x, z, _ in q]; l.append(l[0])
    for w, k in ((11, (15, 15, 30, 255)), (7, c + (255,))): d.line(l, fill=k, width=round(w * u), joint='curve')
    n = len(q); m = round(24 / (T[nom]['longueur'] / n))
    for i in range(m // 2, n, m):
        x, y = P(q[i][0], q[i][1]); a = q[i][2]; dx, dy = math.sin(a), math.cos(a); g = 15 * u; t = [(x + dx * g, y + dy * g), (x - dx * g * .7 - dy * g * .85, y - dy * g * .7 + dx * g * .85), (x - dx * g * .7 + dy * g * .85, y - dy * g * .7 - dx * g * .85)]; d.polygon(t, fill=c + (255,), outline=(15, 15, 30, 255))
def etiq(x, z, t, s=19, ancre='mm'):
    x, y = P(x, z); s = round(s * u); b = d.textbbox((x, y), t, F(s), anchor=ancre); d.rounded_rectangle((b[0] - 9, b[1] - 6, b[2] + 9, b[3] + 6), 7, fill=(18, 16, 34, 215)); d.text((x, y), t, (255, 246, 224), F(s), anchor=ancre)
for x, z, t in ((-17, -28, 'Avenue des tours'), (28, 10, 'Rue des néons'), (-13, 28, 'Vieille ville'), (-29, -12, 'Zone détruite'), (57, -66, 'Pont routier et fresques'), (57, 66, 'Marché couvert'), (-57, 66, 'Rempart'), (-57, -66, 'Chantier et grue'), (0, 0, 'Place')): etiq(x, z, t)
x = -74; etiq(x, -76.5, f"Bleu : la ceinture, {T['ceinture']['longueur']:.0f} m.  Jaune : le circuit par les quatre rues, {T['circuit']['longueur']:.0f} m.", 17, 'lm'); im.save(sys.argv[2])
