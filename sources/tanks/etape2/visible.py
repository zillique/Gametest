"""Ce qui se voit depuis les chaussees et la place, d'apres les volumes de plan.json : sert a choisir la finesse de la lumiere, jamais dans le jeu.
vu = visible('A1') ; vu(places, directions) -> True si un point au moins de la surface se voit d'un des points de la route"""
import math, os, json, numpy as np
PLAN = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../maquette/plan.json'))
YEUX = (2.6, 7.)   # hauteurs de camera
class Visible:
    def __init__(s, nom, pas=2.5, p=PLAN):
        L = [(q['x0'], q['z0'], q['x1'], q['z1']) for q in [r['chaussee'] for r in p['rues']] + [p['place']]]; a, b = p['ceinture']['chaussee']; L += [(-b, -b, b, -a), (-b, a, b, b), (-b, -b, -a, b), (a, -b, b, b)]
        s.yeux = np.array([[x, y, z] for x0, z0, x1, z1 in L for x in np.arange(x0 + .6, x1, pas) for z in np.arange(z0 + .6, z1, pas) for y in YEUX]); B = []; s.rond = []; moi = None
        for b in p['immeubles'] + p['coeurs_ilot']:
            q = b['orientation'] % 180 != 0; w, d = (b['profondeur'], b['largeur']) if q else (b['largeur'], b['profondeur']); H = b.get('hauteur') or b['h_rdc'] + (max(b['profil']) - 1 if b.get('profil') else b['etages']) * b['h_etage']
            if b['id'] == nom: moi = b; continue
            if b.get('modele') in ('ossature', 'facade-seule'): continue   # on voit a travers
            if 'ronde' in b.get('modele', ''): s.rond.append((b['x'], b['z'], min(w, d) / 2, H)); continue
            n = len(b['profil']) if b.get('profil') else 1; c = round(math.cos(math.radians(b['orientation'])))
            for i in range(n):   # maison en ruine : chaque travee a sa hauteur, les murs avant sont troues
                x0, x1 = b['x'] - w / 2, b['x'] + w / 2
                if n > 1 and not q: l = w / n; u = b['x'] + c * (-w / 2 + (i + .5) * l); x0, x1 = u - l / 2, u + l / 2; H = b['h_rdc'] + (b['profil'][i] - 1) * b['h_etage']
                B.append((x0, 0, b['z'] - d / 2, x1, H, b['z'] + d / 2))
        s.B = np.array(B); s.moi = np.zeros((0, 6)); s.cache = {}
    def corps(s, boites): s.moi = np.array(boites, float).reshape(-1, 6); return s   # volumes pleins de l'immeuble lui-meme, un peu retrecis
    def libres(s, P):   # yeux qui voient ce point, sans regarder l'orientation
        k = tuple(np.round(P / .4).astype(int))
        if k in s.cache: return s.cache[k]
        P = np.array(k) * .4; D = s.yeux - P; ok = np.ones(len(D), bool); D = np.where(abs(D) < 1e-6, 1e-6, D); B = np.concatenate([s.B, s.moi]); t0 = (B[None, :, :3] - P) / D[:, None]; t1 = (B[None, :, 3:] - P) / D[:, None]; a = np.minimum(t0, t1).max(2); b = np.maximum(t0, t1).min(2); ok &= ~((a < b) & (b > .004) & (a < 1)).any(1)
        for x, z, r, H in s.rond:
            q = D[:, 0] ** 2 + D[:, 2] ** 2; h = (P[0] - x) * D[:, 0] + (P[2] - z) * D[:, 2]; c = (P[0] - x) ** 2 + (P[2] - z) ** 2 - r * r; de = h * h - q * c; t = np.where(de > 0, (-h - np.sqrt(np.maximum(de, 0))) / q, 9.); ok &= ~((t > 0) & (t < 1) & (P[1] + D[:, 1] * t < H))
        s.cache[k] = v = (D / np.linalg.norm(D, axis=1)[:, None])[ok]; return v
    def __call__(s, P, N):
        P = np.asarray(P); h, w = P.shape[:2]; J = [(0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1), (h // 2, w // 2)]; ns = N.reshape(-1, 3); ns = ns[::max(1, len(ns) // 6)]
        for q in [P.reshape(-1, 3).mean(0)] + [P[j] for j in J]:
            v = s.libres(q)
            if len(v) and (v @ ns.T > .03).any(): return True
        return False
GARDES = {}
def visible(nom, corps=()):   # un seul calcul pour les trois niveaux
    if nom not in GARDES: GARDES[nom] = Visible(nom).corps(corps)
    return GARDES[nom]
