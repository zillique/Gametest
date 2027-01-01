"""Limites et distances communes a scene.py, controle.py et budget.py : ecrites une seule fois."""
import math, re
SEUILS = ((25, 28), (50, 55))   # metres, les memes que dans ville.js, lot par lot : voir seuils()
def seuils(n): return dict(A1=((25, 28), (72, 79)), R1=((29, 33), (50, 55))).get(n) or (((26, 29), (50, 55)) if re.match(r'R\d|sol_ouest|debris_', n) else SEUILS)
def essais(n): return [(a + b) / 2 for a, b in seuils(n)]   # metres ou l'on mesure le changement de detail : le milieu de la bande (tour.cjs fait le meme calcul)
PAGES_PREVUES = dict(A1=3, R3=3, R1=4, debris_2=4, R2=5, debris_0=5, debris_3=5, R4=6, R5=6, debris_1=6, R6=7, sol_ouest=7)   # page de lumiere de chaque lot, pour tenir en 8 pages ; sans place ou sans ligne ici : la premiere page ou il y a de la place
MARGE = {'vieille-ville': 5, 'detruite': 0, 'neons': -4, 'tours': -5}   # metres ajoutes au bord, par quartier : ce qui redonne la distance acceptee sur le modele du quartier (V1 a 5 m ; N1 et A1 juges a leur milieu, a 4 et 5 m derriere leur mur)
AU_CENTRE = ('N1', 'A1')   # modeles acceptes avec la distance a leur milieu ; tous les autres immeubles se jugent a la distance de leur bord
ELOIGNE = {'R1': 2}   # exceptions, immeuble par immeuble : 'X9': 2. A ajouter quand tour.cjs ou axe.cjs trouve plus de 1,11 %
TRIANGLES = {'vieille-ville': (24000, 6000, 1500), 'detruite': (24000, 6000, 1500), 'neons': (20000, 6000, 1500), 'tours': (16000, 6000, 1500)}   # par immeuble. De pres : ce qui se voit d'une chaussee a moins de 33 m, plus une marge ; les modeles en montrent 20 889 (V1), 22 226 (R1), 16 970 (N1) et 8 288 (A1). Le reste ne se voit jamais : ne pas le fabriquer de pres (faces.py)
DEJA = {'V1': (29272, 5982, 1500), 'N1': (23226, 5978, 1262), 'A1': (21659, 5990, 1474), 'R1': (23783, 4513, 902)}   # modeles acceptes : cout reel, inchange
MINI = {'neons': 16}   # points de lumiere par metre sous 15 m ; 12 partout ailleurs, 4 au-dessus
MODELES = ('V1', 'N1', 'A1', 'R1', 'sol_sud')   # acceptes avant ces controles : leurs ecarts sont affiches, sans refuser le lot
REDUCTION = ('mixte', 3.)   # lumiere reduite (demi.py), reglage montre au commanditaire et accepte le 30/12/2026 (« Q23 OUI ») : ecart sous 3 sur 255. Ne pas le relever sans son accord
SERRE = {f'V{i}': .8 for i in range(1, 9)} | {'V6': .4, 'V7': .6} | {f'R{i}': .8 for i in range(2, 7)} | {'R1': 1.5}   # reglage plus severe, lot par lot, quand l'image change plus que celle de R1
ECART_6M = 7.8   # part des points de l'image, en %, changes de plus de 8 sur 255 a 6 m : celle de R1
ECART_6M_ACCEPTE = {f'V{i}': 11.04 for i in range(2, 8)}   # exception accordee par le commanditaire le 31/12/2026 (« Q29 oui ») : ces six maisons seulement, 11,04 % au plus. Ne pas l'elargir sans son accord
def ecart_permis(n, v): return round(v, 2) <= ECART_6M_ACCEPTE[n] if n in ECART_6M_ACCEPTE else round(v, 1) <= ECART_6M
def bord(n, quartier, x0, z0, x1, z1):
    """rectangle a partir duquel se compte la distance ; un bord rentre jamais plus loin que le milieu"""
    m = ELOIGNE.get(n, MARGE[quartier]); a, b = max(m, (x0 - x1) / 2), max(m, (z0 - z1) / 2); return [round(float(v), 2) for v in (x0 - a, z0 - b, x1 + a, z1 + b)]
def loin(q, x, z): return math.hypot(max(q[0] - x, 0, x - q[2]), max(q[1] - z, 0, z - q[3]))
def hauteur(b):
    """hauteur du mur, comme hauteurMur() dans maquette/commun.js, puis du toit"""
    m = b['hauteur'] if 'h_rdc' not in b else b['h_rdc'] + (max(b['profil']) - 1 if b.get('profil') else b['etages']) * b['h_etage']; return m, m + ((b.get('toit') or {}).get('h') or 0)
