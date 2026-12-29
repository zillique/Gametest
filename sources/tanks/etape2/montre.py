"""Planche et avant / apres. python montre.py <dossier images> <dossier maquette> <dossier sortie>"""
import sys, os; from PIL import Image, ImageDraw, ImageFont
A, M, O = sys.argv[1:4]; P = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
def titre(im, t): d = ImageDraw.Draw(im, 'RGBA'); w = d.textlength(t, font=P); d.rectangle((0, 0, w + 40, 56), fill=(0, 0, 0, 170)); d.text((20, 10), t, font=P, fill='white'); return im
o = lambda d, n, s: Image.open(f'{d}/{n}.png').convert('RGB').resize(s, 3)
S = (1280, 720); av = Image.new('RGB', (2570, 1450), 'white')
for i, n in enumerate(('place', 'rue')): av.paste(titre(o(M, n, S), 'Avant (maquette)'), (0, i * 730)); av.paste(titre(o(A, n, S), 'Après'), (1290, i * 730))
av.save(f'{O}/avant-apres.png')
V = [('place', 'Vue de la place'), ('rue', "L'immeuble V1"), ('boutique', 'La boulangerie'), ('fenetres', 'Fenêtres et colombages'), ('toit', 'Le toit'), ('pied', 'Pied du mur et trottoir')]; T = (960, 540); pl = Image.new('RGB', (1930, 1640), 'white')
for i, (n, t) in enumerate(V): pl.paste(titre(o(A, n, T), t), (i % 2 * 970, i // 2 * 550))
pl.save(f'{O}/planche.png')
