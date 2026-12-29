"""Feu de carburant calcule d'avance : gaz chaud simule en volume, puis planche de 64 images en boucle (8 x 8, 30 images par seconde).
python feu.py <dossier de travail> [hauteur en cellules]   ecrit <dossier>/images/feu.png : gris = chaleur de la flamme, transparence = suie. Le simulateur de Blender 5.3.1 livre pour Python ne demarre pas (erreur interne) : le calcul est refait ici."""
import sys, os, time, numpy as np; from scipy import fft, ndimage as nd; from PIL import Image
T, NZ = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 176
H = 3.6; h = H / NZ; NX, NY = int(2.7 / h) // 8 * 8, int(1.5 / h) // 8 * 8; CHAUFFE, BOUCLE, FONDU, SOUS = 60, 64, 20, 2; dt = 1 / 30 / SOUS; rg = np.random.default_rng(5)
Z, Y, X = np.meshgrid(*[np.arange(n, dtype='f4') for n in (NZ, NY, NX)], indexing='ij'); xm, ym, zm = (X - NX / 2) * h, (Y - NY / 2) * h, Z * h
kx, ky = [2 * np.cos(2 * np.pi * np.arange(n) / n) - 2 for n in (NX // 2 + 1, NY)]; kx = 2 * np.cos(2 * np.pi * np.arange(NX // 2 + 1) / NX) - 2; kz = 2 * np.cos(np.pi * np.arange(NZ) / NZ) - 2
K = (kz[:, None, None] + ky[None, :, None] + kx[None, None, :]).astype('f4'); K[0, 0, 0] = 1
def bruit(s, forme):  # bruit doux qui se repete en x et y
    a = nd.gaussian_filter(rg.standard_normal(forme).astype('f4'), s, mode='wrap'); return a / a.std()
def adv(a, P, mode='nearest'): return nd.map_coordinates(a, P, order=1, mode=mode, prefilter=False)
def pression(u, v, w, div):
    d = (np.roll(u, -1, 2) - np.roll(u, 1, 2) + np.roll(v, -1, 1) - np.roll(v, 1, 1)) / 2; g = np.zeros_like(w); g[1:-1] = (w[2:] - w[:-2]) / 2; g[0] = w[1] / 2; d += g - div
    F = fft.dct(d, axis=0, workers=2); F = fft.rfft2(F, axes=(1, 2), workers=2); F /= K; F[0, 0, 0] = 0; p = fft.idct(fft.irfft2(F, s=(NY, NX), axes=(1, 2), workers=2), axis=0, workers=2).astype('f4')
    u -= (np.roll(p, -1, 2) - np.roll(p, 1, 2)) / 2; v -= (np.roll(p, -1, 1) - np.roll(p, 1, 1)) / 2; w[1:-1] -= (p[2:] - p[:-2]) / 2; w[0] = 0
u, v, w, q, s = [np.zeros((NZ, NY, NX), 'f4') for _ in range(5)]; nap = [bruit(.10 / h, (NY, NX)) for _ in range(4)]; bas = np.exp(-(zm / .07) ** 2); IM = []; t0 = time.time()
bord = (np.clip((1.33 - np.abs(xm)) / .15, 0, 1) * np.clip((.73 - np.abs(ym)) / .10, 0, 1)).astype('f4')   # loin des bords, rien ne passe d'un cote a l'autre
for n in range((CHAUFFE + BOUCLE + FONDU) * SOUS):
    t = n * dt; ph = [np.cos(t * a + b) for a, b in ((5.1, 0), (6.3, 2), (7.9, 4), (4.2, 1))]; tache = sum(a * b for a, b in zip(ph, nap)) / 1.4
    rayon = (xm[0] / .84) ** 2 + (ym[0] / .42) ** 2; nappe = np.clip((1.05 - rayon) * 3 + .35 * tache, 0, 1); src = bas * nappe[None]
    q = np.maximum(q, src * (.80 + .20 * np.clip(tache, -1, 1))); w += dt * src * 9
    chaud = np.clip(q * 1.6, 0, 1) + .10 * np.clip(s, 0, 1.2); w += dt * 15.5 * chaud; force = nd.gaussian_filter(rg.standard_normal((3, NZ, NY, NX)).astype('f4'), (0, .06 / h, .06 / h, .06 / h)); force /= force.std(); g = 7 * chaud * np.sqrt(dt * 30) * dt * 3
    u += force[0] * g; v += force[1] * g; w += force[2] * g * .6
    # tourbillons : on rend aux petites volutes ce que le calcul leur mange
    ox = np.gradient(w, axis=1) - np.gradient(v, axis=0); oy = np.gradient(u, axis=0) - np.gradient(w, axis=2); oz = np.gradient(v, axis=2) - np.gradient(u, axis=1); o = np.sqrt(ox * ox + oy * oy + oz * oz) + 1e-5; gz, gy, gx = np.gradient(o); l = np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-4; gx /= l; gy /= l; gz /= l; e = .30
    u += e * (gy * oz - gz * oy) * dt * 30 * .5; v += e * (gz * ox - gx * oz) * dt * 30 * .5; w += e * (gx * oy - gy * ox) * dt * 30 * .5
    frein = np.exp(-dt * .9); u *= frein; v *= frein; w *= frein; pression(u, v, w, src * .9 * h / dt * .075)
    c = dt / h; P = np.stack([Z - w * c, Y - v * c, X - u * c]); u, v, w = (adv(a, P) for a in (u, v, w))
    P = np.stack([Z - w * c, Y - v * c, X - u * c]); R = np.stack([Z + w * c, Y + v * c, X + u * c])
    def net(a): b = adv(a, P); m = b + .5 * (a - adv(b, R)); I = nd.maximum_filter(b, 3); J = nd.minimum_filter(b, 3); return np.clip(m, J, I)   # deplacement net, sans flou
    q, s = net(q), net(s); perte = .54 + .75 * np.clip(.35 - q, 0, 1); q = np.maximum(0, q - perte * dt) * bord; s = (s + dt * 6.0 * np.clip(.40 - q, 0, 1) * (q > .03)) * bord * np.exp(-dt * .9)
    if n % SOUS == SOUS - 1 and n // SOUS >= CHAUFFE:
        # regard de face : la suie de devant cache la flamme de derriere
        cs = np.cumsum(s, axis=1) * h; voile = np.exp(-2.2 * cs); em = nd.gaussian_filter(np.clip(q * 1.35, 0, 1) ** 1.4, .4) * voile; F = 1 - np.exp(-(em * (.45 + .55 * np.clip(zm / .35, 0, 1))).sum(1) * h * 4.6); S = 1 - np.exp(-3.4 * s.sum(1) * h); IM.append((F, S))
    if n % 40 == 0: print(n, 'chaleur %.2f suie %.2f montee %.1f m/s' % (q.max(), s.max(), w.max()), round(time.time() - t0), 's', flush=True)
A = np.array(IM); L = A[:BOUCLE].copy()
for i in range(FONDU): k = (i + 1) / (FONDU + 1); k = k * k * (3 - 2 * k); L[i] = A[BOUCLE + i] * (1 - k) + A[i] * k    # la fin rejoint le debut
np.save(f'{T}/images/feu.npy', L.astype('f2')); C = 256; P = np.zeros((C * 8, C * 8, 4), 'u1')
for i, (F, S) in enumerate(L):
    for k, a in ((0, F ** .8), (3, S)):
        im = np.asarray(Image.fromarray(a[::-1].astype('f4')).resize((C, C), Image.BICUBIC)); b = np.minimum(np.arange(C), np.arange(C)[::-1]); m = np.clip(b / 10, 0, 1); im = im * m[None] * np.clip(np.arange(C) / 40, 0, 1)[:, None]; im[-2:] = im[-3]
        P[i // 8 * C:(i // 8 + 1) * C, i % 8 * C:(i % 8 + 1) * C, k] = np.clip(im * 255, 0, 255).round()
P[..., 1] = P[..., 2] = P[..., 0]; Image.fromarray(P).save(f'{T}/images/feu.png'); print('planche', P[..., 0].mean(), P[..., 3].mean())
