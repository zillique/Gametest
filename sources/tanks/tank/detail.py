"""Deux petites matieres repetees, pour le grain fin vu de pres : peinture usee et terre. R, G = pente du relief, B = clair ou sombre. python detail.py <dossier> <matieres>"""
import sys, numpy as np; from PIL import Image; S, M = sys.argv[1:3]
def lit(d, n, c): return np.asarray(Image.open(f'{M}/{d}/{n}/1K-JPG/{n}_1K-JPG_{c}.jpg').convert('RGB'), np.float32) / 255
def egal(a): r = np.empty(a.size); r[np.argsort(a.ravel(), kind='stable')] = np.linspace(0, 1, a.size); return r.reshape(a.shape)
def fait(nom, d, n, force, lum):
    b = egal(lum); o = lit(d, n, 'NormalGL'); o = np.stack([(o[..., 0] - .5) * force + .5, (o[..., 1] - .5) * force + .5, .5 + (b - .5) * .92], 2); Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8)).save(f'{S}/images/{nom}.png')
from scipy import ndimage as nd
g = nd.gaussian_filter(np.random.default_rng(2).random((1024, 1024)), 1.1, mode='wrap'); a = lit('painted-metal', 'PaintedMetal012', 'Roughness')[..., 0]; b = lit('surface-imperfections', 'SurfaceImperfections015', 'Roughness')[..., 0] if __import__('os').path.exists(f'{M}/surface-imperfections/SurfaceImperfections015/1K-JPG/SurfaceImperfections015_1K-JPG_Roughness.jpg') else lit('surface-imperfections', 'SurfaceImperfections015', 'Color')[..., 0]
fait('detail_peinture', 'painted-metal', 'PaintedMetal004', 1.6, egal(b) * .55 + egal(a) * .25 + egal(g) * .35); fait('detail_terre', 'ground', 'Ground006', 1.3, egal(lit('ground', 'Ground006', 'Color').mean(2)) * .6 + egal(lit('ground', 'Ground006', 'Displacement')[..., 0]) * .5)
