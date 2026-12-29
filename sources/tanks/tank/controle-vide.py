"""Plus grand rond de peinture sans aucun detail (arete, joint, boulon, soudure, autre matiere) sur les faces visibles. python controle-vide.py <dossier>"""
import sys, os, json; import numpy as np; from scipy.spatial import cKDTree; S = sys.argv[1]; pire = 0
for A in 'AB':
    c = {k: np.load(f'{S}/cartes/{k}_{A}.npy').astype(np.float32) for k in ('pos', 'tag', 'nor', 'creux')}; m = c['pos'][..., 3] > .5; p = c['pos'][m][:, :3]; p = np.stack([-p[:, 1], p[:, 0], p[:, 2]], 1); t = np.rint(c['tag'][m][:, 0] * 16); cr = c['creux'][m]; n = c['nor'][m][:, 2] * 2 - 1
    import scipy.ndimage as nd
    f = lambda v: (lambda a: nd.uniform_filter(a, 5) / np.maximum(nd.uniform_filter(m.astype(np.float32), 5), 1e-3))(np.where(m, v, 0))[m]
    a = np.zeros(m.shape, np.float32); a[m] = 1 - cr[:, 1]; ar = f(a); a[m] = 1 - cr[:, 2]; cv = f(a); pe = np.load(f'{S}/cartes/peint_B.npy')[m] if A == 'B' and os.path.exists(f'{S}/cartes/peint_B.npy') else np.zeros(len(p), bool); d = pe | (ar > .14) | (cv > .22) | (t != 0); vis = (~d) & (cr[:, 0] > .55) & (n > -.35)
    if A == 'A': vis &= ~((np.abs(p[:, 1]) < 1.1) & (p[:, 2] < 1.1) & (np.abs(p[:, 0]) < 3.0))
    if A == 'B': vis &= ~((p[:, 0] < 1.05) & (np.abs(p[:, 1]) < .40) & (p[:, 2] < 2.17) & (p[:, 0] > .5))   # tambour du masque, dans la tourelle
    vis &= ~((np.hypot(p[:, 0], p[:, 1]) < 1.25) & (p[:, 2] < 1.62))   # sous la tourelle, jamais visible
    q = p[vis][::9]; D, _ = cKDTree(p[d][::2]).query(q, workers=2); o = np.argsort(-D)[:60000]; vu = []
    for i in o:
        if all(np.linalg.norm(q[i] - v[0]) > .4 for v in vu): vu.append((q[i], 2 * D[i]))
        if len(vu) == 14: break
    pire = max(pire, vu[0][1]); print({'A': 'caisse', 'B': 'tourelle et canon'}[A], [(f'{v[1]:.2f} m', 'en f, l, z', [round(float(x), 2) for x in v[0]]) for v in vu])
print('OK ' if pire <= .60 else 'NON', f'plus grande surface sans detail : {pire:.2f} m pour 0,60')
