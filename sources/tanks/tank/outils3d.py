"""Petites formes de base. Repere du tank : f = vers l'avant, l = vers la gauche, z = vers le haut (metres).
Blender : x = l, y = -f. Fichier GLB : X = l, Y = z, Z = f, donc l'avant du tank est +Z."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, noise

PEINT, METAL, CAOUT, TOILE, VERRE, BOIS, NOIR, PHARE, ROUGE, BIDON, CABLE, FILET, CHENILLE, INOX, SOUD = range(15)
def V(f, l, z): return Vector((l, -f, z))

class Piece:
    """Une piece du tank : un seul maillage, avec pour chaque face sa matiere et son numero de forme."""
    def __init__(s, nom, pivot=(0, 0, 0), atlas='A'):
        s.nom, s.pivot, s.atlas, s.bm = nom, pivot, atlas, bmesh.new()
        L = s.bm.faces.layers
        s.mat, s.cle, s.inst, s.ordre, s.forme = (L.int.new(n) for n in ('mat', 'cle', 'inst', 'ordre', 'forme'))
        s.cles, s.nb, s.nform = {}, {}, 0
    def ajoute(s, bm, mat=PEINT, cle=None, mats=None):
        bm.normal_update(); bm.verts.index_update(); s.nform += 1
        if cle is None: k, i = 0, 0
        else: k = s.cles.setdefault(cle, len(s.cles) + 1); i = s.nb.get(k, 0); s.nb[k] = i + 1
        vs = [s.bm.verts.new(v.co) for v in bm.verts]
        for j, f in enumerate(bm.faces):
            try: g = s.bm.faces.new([vs[v.index] for v in f.verts])
            except ValueError: continue
            g[s.mat] = mats[f.material_index] if mats else mat; g[s.cle], g[s.inst], g[s.ordre], g[s.forme] = k, i, j, s.nform
        bm.free()
    def objet(s, angle=32):
        me = bpy.data.meshes.new(s.nom); piv = V(*s.pivot)
        for v in s.bm.verts: v.co -= piv
        s.bm.normal_update()
        for f in s.bm.faces: f.smooth = True
        for e in s.bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(9) < math.radians(75 if all(f[s.mat] in (TOILE, FILET) for f in e.link_faces) else angle)
        bmesh.ops.triangulate(s.bm, faces=[f for f in s.bm.faces if len(f.verts) > 4])
        s.bm.to_mesh(me); o = bpy.data.objects.new(s.nom, me); o.location = piv; bpy.context.scene.collection.objects.link(o); o['atlas'] = s.atlas; return o

def tourne(bm, m): bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
def axe(a, b):
    """matrice qui met l'axe z local sur le segment a vers b, origine en a"""
    d = (b - a).normalized(); return Matrix.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
def biseau(bm, b, seg=1, angle=20):
    if b: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle)], offset=b, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
def solide(pts, b=.008, seg=1):
    """volume convexe passant par des points (f, l, z)"""
    bm = bmesh.new()
    for p in pts: bm.verts.new(V(*p))
    r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.2), verts=bm.verts, edges=bm.edges); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); biseau(bm, b, seg); return bm
def profil(poly, l0, l1, b=.008): return solide([(f, l, z) for f, z in poly for l in (l0, l1)], b)
def sym(pts): return [(f, s * l, z) for f, l, z in pts for s in (1, -1)]
def boite(c, t, b=.006, rot=None, sans=None, seg=1):
    """boite de centre c et de taille t (f, l, z) ; rot = matrice ; sans = faces cachees a retirer ('-z', '+f'...)"""
    if seg == 1 and sorted(t)[1] < .075: b = 0          # tres petit : l'arrondi vient de l'image de relief, pas des triangles
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(t[1], t[0], t[2]), verts=bm.verts)
    if sans:
        dirs = {'z': (0, 0, 1), 'f': (0, -1, 0), 'l': (1, 0, 0)}
        for x in sans.split(): d = Vector(dirs[x[1]]) * (1 if x[0] == '+' else -1); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(d) > .9], context='FACES')
    biseau(bm, b, seg); m = Matrix.Translation(V(*c)); tourne(bm, m @ rot if rot else m); return bm
def R(axe_, deg):
    """rotation : 'l' = autour de l'axe gauche droite (positif leve l'avant), 'f' = roulis, 'z' = positif vers la gauche"""
    return Matrix.Rotation(math.radians(deg if axe_ != 'l' else -deg), 4, {'l': 'X', 'f': 'Y', 'z': 'Z'}[axe_])
def revolution(pr, a, b, n=16, phase=0, bout0=False, bout1=False):
    """tour : pr = liste de (distance le long de l'axe, rayon[, indice de matiere]) ; axe de a vers b"""
    bm = bmesh.new(); m = axe(V(*a), V(*b)); cercles = []
    for p in pr:
        cercles.append([bm.verts.new((p[1] * math.cos(t), p[1] * math.sin(t), p[0])) for t in (phase + 2 * math.pi * i / n for i in range(n))] if p[1] > 1e-6 else [bm.verts.new((0, 0, p[0]))])
    for k in range(len(pr) - 1):
        A, B = cercles[k], cercles[k + 1]; mi = pr[k][2] if len(pr[k]) > 2 else 0
        for i in range(n):
            j = (i + 1) % n
            if len(A) == 1 and len(B) == 1: continue
            vs = [A[0], B[j], B[i]] if len(A) == 1 else [A[i], A[j], B[0]] if len(B) == 1 else [A[i], A[j], B[j], B[i]]
            bm.faces.new(vs).material_index = mi
    if bout0: bm.faces.new(cercles[0][::-1])
    if bout1: bm.faces.new(cercles[-1])
    tourne(bm, m); return bm
def cyl(a, b, r, n=12, r2=None, ch=0, bout0=False, bout1=True):
    L = (V(*b) - V(*a)).length; r2 = r if r2 is None else r2
    pr = [(0, r)] + ([(L - ch, r2), (L, r2 - ch)] if ch else [(L, r2)]); return revolution(pr, a, b, n, bout0=bout0, bout1=bout1)
def boulon(p, n, r=.013, h=.012):
    a = Vector(p); return cyl(a, a + Vector(n).normalized() * h, r, 5 if r > .0095 else 4, r * .92)   # p et n en (f, l, z)
def barre(pts, r=.012, n=6, ferme=False, lobes=0, tours=0, plat=1):
    """tuyau le long de points (f, l, z) ; lobes et tours : section en corde torsadee"""
    P = [V(*p) for p in pts]; bm = bmesh.new(); N = len(P); rang = []; u = None
    for i, p in enumerate(P):
        t = ((P[(i + 1) % N] if ferme or i < N - 1 else p) - (P[i - 1] if ferme or i else p)).normalized()
        if u is None: u = t.orthogonal().normalized()
        u = (u - t * u.dot(t)).normalized(); w = t.cross(u); a0 = tours * 2 * math.pi * i / N
        rang.append([bm.verts.new(p + (u * math.cos(a) + w * math.sin(a) * plat) * r * (1 + (.22 * math.cos(lobes * (a - a0)) if lobes else 0))) for a in (2 * math.pi * k / n for k in range(n))])
    for i in range(N if ferme else N - 1):
        A, B = rang[i], rang[(i + 1) % N]
        for k in range(n): bm.faces.new([A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]])
    if not ferme: bm.faces.new(rang[0][::-1]); bm.faces.new(rang[-1])
    return bm
def soudure(a, b, n, r=.009):
    """cordon de soudure : petit bourrelet triangulaire entre a et b, pose sur une surface de normale n"""
    A, B, n = V(*a), V(*b), V(*n).normalized(); d = (B - A).normalized(); c = d.cross(n) * r * 1.25; bm = bmesh.new()
    x = [bm.verts.new(p + q) for p in (A, B) for q in (c, n * r * .75, -c)]
    bm.faces.new([x[0], x[3], x[4], x[1]]); bm.faces.new([x[1], x[4], x[5], x[2]]); bm.normal_update()
    if bm.faces and sum((f.normal for f in bm.faces), Vector()).dot(n) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm
def sac(c, t, rot=None, graine=0, n=12, m=7, carre=.55, bosse=.12):
    """forme molle (sac, bache) : boite gonflee et bosselee"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=m, radius=1)
    for v in bm.verts:
        p = Vector([math.copysign(abs(x) ** carre, x) for x in v.co]); q = p * 1.7 + Vector((graine * 7.3, 1.7, graine)); p *= 1 + bosse * noise.noise(q) + bosse * .5 * noise.noise(q * 2.7); v.co = (p.x * t[1] / 2, p.y * t[0] / 2, p.z * t[2] / 2)
    m_ = Matrix.Translation(V(*c)); tourne(bm, m_ @ rot if rot else m_); return bm
def rouleau(a, b, r, graine=0, n=12, seg=10, bosse=.16):
    """rouleau de toile ou de filet, ecrase et irregulier"""
    A, B = V(*a), V(*b); m = axe(A, B); L = (B - A).length; bm = bmesh.new(); rg = []
    for i in range(seg + 1):
        s = i / seg; rr = r * (1 if 0 < i < seg else .86)
        rg.append([bm.verts.new(m @ Vector((math.cos(a) * rr * (1 + bosse * noise.noise((math.cos(a) * 1.5, math.sin(a) * 1.5, s * L / r * .55 + graine * 9))), math.sin(a) * rr * (1 + bosse * noise.noise((math.cos(a) * 1.5 + 5, math.sin(a) * 1.5, s * L / r * .55 + graine * 9))), s * L))) for a in (2 * math.pi * k / n for k in range(n))])
    for i in range(seg):
        for k in range(n): bm.faces.new([rg[i][k], rg[i][(k + 1) % n], rg[i + 1][(k + 1) % n], rg[i + 1][k]])
    bm.faces.new(rg[0][::-1]); bm.faces.new(rg[-1]); return bm

def elague(P, rayons=56):
    """retire les faces enfermees a l'interieur, que personne ne peut voir : aucun rayon n'en sort"""
    from mathutils.bvhtree import BVHTree
    bm = P.bm; bm.normal_update(); bm.faces.ensure_lookup_table(); arbre = BVHTree.FromBMesh(bm); rnd = random.Random(3); dirs = []
    for i in range(rayons): z = (i + .5) / rayons; a = i * 2.399963; q = math.sqrt(1 - z * z); dirs.append((q * math.cos(a), q * math.sin(a), z))
    cache = {}; vus = set(); seul = []
    for f in bm.faces:
        n = f.normal; t = n.orthogonal(); b = n.cross(t); vu = False; tris = [(f.verts[0].co, f.verts[i].co, f.verts[i + 1].co) for i in range(1, len(f.verts) - 1)]; nb = min(60, 26 + int(f.calc_area() * 160))
        for k in range(nb):
            A, B, C_ = tris[k % len(tris)]; u, v = rnd.random(), rnd.random(); (u, v) = (1 - u, 1 - v) if u + v > 1 else (u, v); p = A + (B - A) * u + (C_ - A) * v + n * 2e-4
            for j in range(rayons):
                d = dirs[(j * 11 + k) % rayons]; 
                if arbre.ray_cast(p, t * d[0] + b * d[1] + n * d[2])[0] is None: vu = True; break
            if vu: break
        cle = (f[P.cle], f[P.ordre]) if f[P.cle] else None
        if vu: vus.add(cle or f.index)
    ote = [f for f in bm.faces if ((f[P.cle], f[P.ordre]) if f[P.cle] else f.index) not in vus]; n = len(ote); bmesh.ops.delete(bm, geom=ote, context='FACES'); return n
