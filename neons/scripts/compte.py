import sys,json,importlib,collections; sys.path.insert(0,'.'); from forge import *; import communs, outils_neons as O
S='../don'; n=sys.argv[1]; p=json.load(open('../maquette/plan.json')); Z={}; [Z.update(json.load(open(f'{S}/mat/{q}.json'))) for q in ('divers','affiches','ruines','boutiques','neons')]; communs.prepare(Z); ini=O.Neon.__init__
def note(s,f,*a): ini(s,f,*a); f.regle=None
O.Neon.__init__=note; C=collections.defaultdict(lambda:[0,0,0])
def ligne():
    f=sys._getframe(2); r=None
    while f:
        if f.f_code.co_filename.endswith(n.lower()+'.py'): r=r or (f.f_lineno)
        f=f.f_back
    return r
class F(Forge):
    def pousse(s,mat,P,N_,U,I,*a,**o): C[ligne()][s.niv]+=np.asarray(I).reshape(-1,3).shape[0]; super().pousse(mat,P,N_,U,I,*a,**o)
    def pose(s,nom,*a,**o): C[ligne()][s.niv]+=sum(len(q['i'].reshape(-1,3)) for q in MODELES[nom]['niveaux'][s.niv].values()); super().pose(nom,*a,**o)
b=next(q for q in p['immeubles'] if q['id']==n)
for k in range(3): f=F(3,k); importlib.import_module(n.lower()).construit(f,b,Z,[q for q in p['enseignes'] if q['immeuble']==n])
L=open(n.lower()+'.py').read().split('\n'); print('total',[sum(v[k] for v in C.values()) for k in range(3)])
for l,v in sorted(C.items(),key=lambda q:-q[1][int(sys.argv[2])])[:int(sys.argv[3])]: print(l,v,L[l-1].strip()[:95])
